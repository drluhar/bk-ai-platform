"""Rebuild chunks for documents whose paragraphs already exist, without
re-fetching or re-extracting HTML. Useful when only chunking parameters
(target/max/overlap tokens) change.

Run with: python -m app.jobs.chunk_documents --document-id <uuid>
"""
from __future__ import annotations

import argparse
import uuid

from sqlalchemy import select

from app.db.engine import get_session
from app.db.models import Paragraph
from app.db.repos.chunk_repo import ChunkRepository
from app.extract.chunking import Chunker
from app.logging import configure_logging, get_logger
from app.schemas.extracted import ParagraphData

logger = get_logger(component="chunk_documents")


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--document-id", required=True, type=uuid.UUID)
    args = parser.parse_args()

    with get_session() as session:
        rows = session.scalars(
            select(Paragraph).where(Paragraph.document_id == args.document_id).order_by(Paragraph.para_index)
        ).all()
        if not rows:
            logger.warning("no_paragraphs_found", document_id=str(args.document_id))
            return

        paragraphs = [
            ParagraphData(
                para_index=row.para_index,
                section_index=0,
                text=row.text,
                language_code=row.language_code,
                char_start=row.char_start,
                char_end=row.char_end,
            )
            for row in rows
        ]
        paragraph_id_by_index = {row.para_index: row.id for row in rows}

        chunks = Chunker().build_chunks(paragraphs)
        ChunkRepository(session).replace_all(args.document_id, chunks, paragraph_id_by_index)
        logger.info("chunks_rebuilt", document_id=str(args.document_id), num_chunks=len(chunks))


if __name__ == "__main__":
    main()
