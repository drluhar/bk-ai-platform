from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db.models import CrawlError, CrawlRun


class CrawlRunRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def start(self, source_id: int, job_type: str, max_pages: int | None) -> CrawlRun:
        run = CrawlRun(source_id=source_id, job_type=job_type, status="running", max_pages=max_pages)
        self.session.add(run)
        self.session.flush()
        return run

    def update_counts(
        self,
        run: CrawlRun,
        *,
        pages_discovered: int | None = None,
        pages_fetched: int | None = None,
        pages_extracted: int | None = None,
        pages_failed: int | None = None,
    ) -> None:
        if pages_discovered is not None:
            run.pages_discovered = pages_discovered
        if pages_fetched is not None:
            run.pages_fetched = pages_fetched
        if pages_extracted is not None:
            run.pages_extracted = pages_extracted
        if pages_failed is not None:
            run.pages_failed = pages_failed
        self.session.flush()

    def finish(self, run: CrawlRun, status: str, notes: str = "") -> None:
        run.status = status
        run.notes = notes
        run.finished_at = datetime.now(timezone.utc)
        self.session.flush()


class CrawlErrorRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def log(
        self,
        crawl_run_id: int,
        source_id: int,
        url: str,
        stage: str,
        error_type: str,
        message: str = "",
        status_code: int | None = None,
        traceback_text: str = "",
    ) -> CrawlError:
        err = CrawlError(
            crawl_run_id=crawl_run_id,
            source_id=source_id,
            url=url,
            stage=stage,
            error_type=error_type,
            message=message,
            status_code=status_code,
            traceback_text=traceback_text,
        )
        self.session.add(err)
        self.session.flush()
        return err
