"""StructureExtractor: converts headings into ordered document_section records.

If a page has no meaningful headings, emit one synthetic "Main Content"
section so paragraphs always belong to a section.
"""
from __future__ import annotations

from bs4 import Tag

from app.schemas.extracted import SectionData

_HEADING_TAGS = ("h1", "h2", "h3", "h4")


class StructureExtractor:
    def extract_sections(self, main: Tag) -> list[SectionData]:
        headings = main.find_all(_HEADING_TAGS)
        if not headings:
            return [SectionData(section_index=0, heading="Main Content", heading_level=None)]

        sections: list[SectionData] = []
        for index, heading in enumerate(headings):
            level = int(heading.name[1])
            sections.append(
                SectionData(
                    section_index=index,
                    heading=heading.get_text(strip=True),
                    heading_level=level,
                )
            )
        return sections
