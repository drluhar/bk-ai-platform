"""ParagraphExtractor: extracts normalized paragraphs in reading order.

This is the most important extraction step — poor paragraph boundaries lead
directly to poor chunks and poor citations. Each paragraph is attached to the
nearest active section (by document order) so downstream chunking and UI
rendering can group text under the correct heading.
"""
from __future__ import annotations

from bs4 import Tag

from app.schemas.extracted import ParagraphData
from app.utils.text import collapse_whitespace, is_junk_paragraph

_HEADING_TAGS = ("h1", "h2", "h3", "h4")
_TEXT_TAGS = ("p", "li", "blockquote")


class ParagraphExtractor:
    def extract_paragraphs(self, main: Tag, language_code: str) -> list[ParagraphData]:
        paragraphs: list[ParagraphData] = []
        current_section_index = 0
        para_index = 0
        char_cursor = 0
        seen_heading = False

        for node in main.descendants:
            if not isinstance(node, Tag):
                continue

            if node.name in _HEADING_TAGS:
                current_section_index = current_section_index + 1 if seen_heading else 0
                seen_heading = True
                continue

            if node.name not in _TEXT_TAGS:
                continue

            text = collapse_whitespace(node.get_text(" ", strip=True))
            if not text or is_junk_paragraph(text):
                continue

            start = char_cursor
            end = start + len(text)
            char_cursor = end + 1  # +1 for the paragraph-joining newline

            paragraphs.append(
                ParagraphData(
                    para_index=para_index,
                    section_index=current_section_index,
                    text=text,
                    language_code=language_code,
                    char_start=start,
                    char_end=end,
                )
            )
            para_index += 1

        return paragraphs
