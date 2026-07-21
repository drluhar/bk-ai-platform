from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SourceSeed:
    name: str
    base_url: str
    description: str = ""
    is_active: bool = True


# Pilot seed sources for BKDRLuhar and Babamurli.
PILOT_SOURCES: list[SourceSeed] = [
    SourceSeed(
        name="bkdrluhar.com",
        base_url="https://bkdrluhar.com",
        description="Brahma Kumaris - Dr. Luhar teachings source",
    ),
    SourceSeed(
        name="babamurli.com",
        base_url="https://babamurli.com",
        description="Brahma Kumaris Murli source",
    ),
]
