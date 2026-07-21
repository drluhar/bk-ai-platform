"""Core pipeline classes: PageProcessor and CrawlJobRunner.

Each page moves through the same deterministic pipeline so the resulting
rows are reproducible and easy to debug:

    fetch -> clean -> extract_metadata -> extract_structure
          -> extract_paragraphs -> persist_document -> build_chunks

Embeddings are intentionally NOT generated here — see app/jobs/embed_chunks.py
(future work) which reads chunks without an embedding row on a separate,
independent schedule.
"""
from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.crawler.client import HttpFetcher
from app.crawler.frontier import UrlFrontier
from app.crawler.sitemap import SitemapLoader
from app.db.repos.chunk_repo import ChunkRepository
from app.db.repos.crawl_repo import CrawlErrorRepository, CrawlRunRepository
from app.db.repos.document_repo import DocumentRepository
from app.db.repos.paragraph_repo import ParagraphRepository
from app.db.repos.section_repo import DocumentSectionRepository
from app.db.repos.source_repo import SourceRepository
from app.extract.chunking import Chunker
from app.extract.html_cleaner import parse_html, strip_boilerplate
from app.extract.metadata import MetadataExtractor
from app.extract.paragraphs import ParagraphExtractor
from app.extract.structure import StructureExtractor
from app.logging import get_logger
from app.schemas.crawl import CrawlRunResult, FetchedPage
from app.schemas.extracted import ExtractedDocument
from app.sites.base import BaseSiteAdapter
from app.utils.urls import external_id_from_url

logger = get_logger(component="pipeline")


class PageProcessor:
    """Processes a single fetched page end to end into document,
    document_section, paragraph, and chunk rows."""

    def __init__(self, adapter: BaseSiteAdapter, chunker: Chunker | None = None) -> None:
        self.adapter = adapter
        self.metadata_extractor = MetadataExtractor()
        self.structure_extractor = StructureExtractor()
        self.paragraph_extractor = ParagraphExtractor()
        self.chunker = chunker or Chunker()

    def extract_page(self, html: str, url: str) -> ExtractedDocument:
        soup = parse_html(html)
        soup = strip_boilerplate(soup)
        main = self.adapter.extract_main_html(soup)

        language_code = self.adapter.extract_language_code(url, soup)
        cleaned_text = main.get_text(" ", strip=True)
        murli_fields = self.adapter.extract_murli_fields(url, soup)

        extracted = ExtractedDocument(
            external_id=external_id_from_url(url),
            canonical_url=self.metadata_extractor.extract_canonical_url(soup, url),
            doc_type=self.adapter.extract_doc_type(url, soup),
            title=self.adapter.extract_title(soup, main),
            language_code=language_code,
            original_language_code=None,
            murli_type=murli_fields.get("murli_type"),
            murli_date=murli_fields.get("murli_date"),
            author_name=self.adapter.extract_author(soup),
            tags=self.adapter.extract_tags(soup),
            summary=None,
            published_at=None,
            content_hash=self.metadata_extractor.content_hash(cleaned_text),
            metadata={"main_selector": self.adapter.main_content_selector},
        )
        extracted.sections = self.structure_extractor.extract_sections(main)
        extracted.paragraphs = self.paragraph_extractor.extract_paragraphs(main, language_code)
        return extracted

    def persist(self, session: Session, source_id: int, extracted: ExtractedDocument) -> uuid.UUID:
        document_repo = DocumentRepository(session)
        section_repo = DocumentSectionRepository(session)
        paragraph_repo = ParagraphRepository(session)
        chunk_repo = ChunkRepository(session)

        document = document_repo.upsert(source_id, extracted)

        sections = section_repo.replace_all(document.id, extracted.sections)
        section_id_by_index = {s.section_index: s.id for s in sections}

        paragraphs = paragraph_repo.replace_all(document.id, extracted.paragraphs, section_id_by_index)
        paragraph_id_by_index = {p.para_index: p.id for p in paragraphs}

        chunks = self.chunker.build_chunks(extracted.paragraphs)
        chunk_repo.replace_all(document.id, chunks, paragraph_id_by_index)

        return document.id


class CrawlJobRunner:
    """Runs one crawl job for one source, coordinating discovery, fetch,
    extract, persist, and reporting."""

    def __init__(
        self,
        session: Session,
        adapter: BaseSiteAdapter,
        fetcher: HttpFetcher | None = None,
    ) -> None:
        self.session = session
        self.adapter = adapter
        self.fetcher = fetcher or HttpFetcher()
        self.processor = PageProcessor(adapter)
        self.source_repo = SourceRepository(session)
        self.run_repo = CrawlRunRepository(session)
        self.error_repo = CrawlErrorRepository(session)

    def run(
        self,
        base_url: str,
        seed_urls: list[str],
        max_pages: int,
        job_type: str = "pilot",
        sitemap_url: str | None = None,
    ) -> CrawlRunResult:
        source = self.source_repo.upsert(self.adapter.source_name, base_url)
        run = self.run_repo.start(source.id, job_type, max_pages)

        frontier = UrlFrontier(base_url)
        frontier.add_many(seed_urls)
        if sitemap_url:
            frontier.add_many(SitemapLoader().load(sitemap_url))

        pages_fetched = pages_extracted = pages_failed = 0

        try:
            while len(frontier) and pages_fetched < max_pages:
                url = frontier.pop()
                if url is None or not self.adapter.is_content_url(url):
                    continue

                page = self.fetcher.fetch(url)
                pages_fetched += 1

                if not page.ok:
                    pages_failed += 1
                    self.error_repo.log(
                        run.id, source.id, url, stage="fetch",
                        error_type=page.error or "unknown", status_code=page.status_code,
                    )
                    continue

                try:
                    extracted = self.processor.extract_page(page.html, page.final_url)
                    self.processor.persist(self.session, source.id, extracted)
                    pages_extracted += 1
                except Exception as exc:  # keep the crawl job alive on a single bad page
                    pages_failed += 1
                    logger.warning("page_processing_failed", url=url, error=str(exc))
                    self.error_repo.log(
                        run.id, source.id, url, stage="extract",
                        error_type=type(exc).__name__, message=str(exc),
                    )

                self.run_repo.update_counts(
                    run,
                    pages_discovered=frontier.discovered_count,
                    pages_fetched=pages_fetched,
                    pages_extracted=pages_extracted,
                    pages_failed=pages_failed,
                )

            status = "completed" if pages_failed == 0 else "partial"
            self.run_repo.finish(run, status)
        except Exception:
            self.run_repo.finish(run, "failed")
            raise
        finally:
            self.fetcher.close()

        return CrawlRunResult(
            crawl_run_id=run.id,
            source_name=self.adapter.source_name,
            pages_discovered=frontier.discovered_count,
            pages_fetched=pages_fetched,
            pages_extracted=pages_extracted,
            pages_failed=pages_failed,
            status=run.status,
        )
