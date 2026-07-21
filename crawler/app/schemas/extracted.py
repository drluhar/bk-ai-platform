"""Typed, DB-agnostic extraction outputs.

Keeping extract_page() return one of these lets you unit-test extraction
without touching the database at all (see tests/test_bkdrluhar_extract.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass
class SectionData:
    section_index: int
    heading: str | None
    heading_level: int | None
    start_char: int | None = None
    end_char: int | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class ParagraphData:
    para_index: int
    section_index: int
    text: str
    language_code: str
    char_start: int | None = None
    char_end: int | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class ChunkData:
    chunk_index: int
    first_para_index: int
    last_para_index: int
    text: str
    language_code: str
    tokens_count: int
    char_start: int | None = None
    char_end: int | None = None
    chunk_hash: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class ExtractedDocument:
    external_id: str
    canonical_url: str
    doc_type: str
    title: str | None
    language_code: str
    original_language_code: str | None
    murli_type: str | None
    murli_date: date | None
    author_name: str | None
    tags: list[str]
    summary: str | None
    published_at: datetime | None
    content_hash: str
    metadata: dict = field(default_factory=dict)

    sections: list[SectionData] = field(default_factory=list)
    paragraphs: list[ParagraphData] = field(default_factory=list)
    raw_signals: dict = field(default_factory=dict)
