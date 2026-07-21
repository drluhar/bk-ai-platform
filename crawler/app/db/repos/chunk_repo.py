from __future__ import annotations
import uuid

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.models import Chunk
from app.schemas.extracted import ChunkData


class ChunkRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def replace_all(
        self,
        document_id: uuid.UUID,
        chunks: list[ChunkData],
        paragraph_id_by_index: dict[int, uuid.UUID],
    ) -> list[Chunk]:
        self.session.execute(delete(Chunk).where(Chunk.document_id == document_id))
        rows = [
            Chunk(
                document_id=document_id,
                paragraph_id=paragraph_id_by_index.get(c.first_para_index),
                chunk_index=c.chunk_index,
                text=c.text,
                language_code=c.language_code,
                tokens_count=c.tokens_count,
                char_start=c.char_start,
                char_end=c.char_end,
                chunk_hash=c.chunk_hash,
                metadata_=c.metadata,
            )
            for c in chunks
        ]
        self.session.add_all(rows)
        self.session.flush()
        return rows
