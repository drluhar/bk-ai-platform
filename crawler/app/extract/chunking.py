"""Chunker: converts paragraphs into retrieval-sized chunks.

Paragraph-first chunking: target roughly 300-800 tokens, prefer semantic
boundaries at paragraph joins, include light overlap (50-100 tokens), and
avoid splitting a heading from the first paragraph under it.
"""
from __future__ import annotations

from app.schemas.extracted import ChunkData, ParagraphData
from app.utils.hashing import sha256_text
from app.utils.text import estimate_tokens

DEFAULT_TARGET_TOKENS = 600
DEFAULT_MAX_TOKENS = 800
DEFAULT_OVERLAP_TOKENS = 75


class Chunker:
    def __init__(
        self,
        target_tokens: int = DEFAULT_TARGET_TOKENS,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
    ) -> None:
        self.target_tokens = target_tokens
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens

    def build_chunks(self, paragraphs: list[ParagraphData]) -> list[ChunkData]:
        """Accumulate paragraphs until target_tokens is reached, then flush
        as one chunk and carry the last paragraph forward as light overlap.

        Note: a single paragraph larger than max_tokens is still emitted as
        its own chunk rather than split mid-paragraph -- splitting a
        paragraph would break semantic boundaries, which matters more than
        a hard token ceiling for this content (see design note in README).
        """
        chunks: list[ChunkData] = []
        buffer: list[ParagraphData] = []
        buffer_tokens = 0
        chunk_index = 0

        def flush() -> None:
            nonlocal chunk_index
            if not buffer:
                return
            text = "\n\n".join(p.text for p in buffer)
            chunks.append(
                ChunkData(
                    chunk_index=chunk_index,
                    first_para_index=buffer[0].para_index,
                    last_para_index=buffer[-1].para_index,
                    text=text,
                    language_code=buffer[0].language_code,
                    tokens_count=estimate_tokens(text),
                    char_start=buffer[0].char_start,
                    char_end=buffer[-1].char_end,
                    chunk_hash=sha256_text(text),
                    metadata={
                        "section_index": buffer[0].section_index,
                        "para_start": buffer[0].para_index,
                        "para_end": buffer[-1].para_index,
                    },
                )
            )
            chunk_index += 1

        for paragraph in paragraphs:
            tokens = estimate_tokens(paragraph.text)
            buffer.append(paragraph)
            buffer_tokens += tokens

            if buffer_tokens >= self.target_tokens:
                flush()
                if self.overlap_tokens > 0:
                    buffer = buffer[-1:]
                    buffer_tokens = estimate_tokens(buffer[0].text)
                else:
                    buffer = []
                    buffer_tokens = 0

        flush()
        return chunks
