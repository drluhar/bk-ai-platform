from __future__ import annotations
import uuid

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models import Paragraph
from app.schemas.extracted import ParagraphData


class ParagraphRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_all(
        self,
        document_id: uuid.UUID,
        paragraphs: list[ParagraphData],
        section_id_by_index: dict[int, uuid.UUID],
    ) -> list[Paragraph]:
        self.session.execute(delete(Paragraph).where(Paragraph.document_id == document_id))
        rows = [
            Paragraph(
                document_id=document_id,
                section_id=section_id_by_index.get(p.section_index),
                para_index=p.para_index,
                text=p.text,
                language_code=p.language_code,
                char_start=p.char_start,
                char_end=p.char_end,
                metadata_=p.metadata,
            )
            for p in paragraphs
        ]
        self.session.add_all(rows)
        self.session.flush()
        return rows
