from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Document
from app.schemas.extracted import ExtractedDocument


class DocumentRepository:
    """Idempotent upsert keyed on (source_id, external_id)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_source_and_external_id(self, source_id: int, external_id: str) -> Document | None:
        return self.session.scalar(
            select(Document).where(
                Document.source_id == source_id,
                Document.external_id == external_id,
            )
        )

    def upsert(self, source_id: int, extracted: ExtractedDocument) -> Document:
        doc = self.get_by_source_and_external_id(source_id, extracted.external_id)
        fields = dict(
            source_id=source_id,
            external_id=extracted.external_id,
            canonical_url=extracted.canonical_url,
            doc_type=extracted.doc_type,
            title=extracted.title,
            language_code=extracted.language_code,
            original_language_code=extracted.original_language_code,
            murli_type=extracted.murli_type,
            murli_date=extracted.murli_date,
            author_name=extracted.author_name,
            tags=extracted.tags,
            summary=extracted.summary,
            published_at=extracted.published_at,
            content_hash=extracted.content_hash,
            metadata_=extracted.metadata,
        )
        if doc:
            for key, value in fields.items():
                setattr(doc, key, value)
            doc.version_no += 1
            return doc

        doc = Document(**fields)
        self.session.add(doc)
        self.session.flush()
        return doc
