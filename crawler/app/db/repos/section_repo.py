from __future__ import annotations
import uuid

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models import DocumentSection
from app.schemas.extracted import SectionData


class DocumentSectionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_all(self, document_id: uuid.UUID, sections: list[SectionData]) -> list[DocumentSection]:
        """Reruns are idempotent: wipe and rewrite sections for this document."""
        self.session.execute(delete(DocumentSection).where(DocumentSection.document_id == document_id))
        rows = [
            DocumentSection(
                document_id=document_id,
                section_index=s.section_index,
                heading=s.heading,
                heading_level=s.heading_level,
                start_char=s.start_char,
                end_char=s.end_char,
                metadata_=s.metadata,
            )
            for s in sections
        ]
        self.session.add_all(rows)
        self.session.flush()
        return rows
