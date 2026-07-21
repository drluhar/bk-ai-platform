from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Source


class SourceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_name(self, name: str) -> Source | None:
        return self.session.scalar(select(Source).where(Source.name == name))

    def upsert(self, name: str, base_url: str, description: str = "") -> Source:
        existing = self.get_by_name(name)
        if existing:
            existing.base_url = base_url or existing.base_url
            existing.description = description or existing.description
            return existing
        source = Source(name=name, base_url=base_url, description=description)
        self.session.add(source)
        self.session.flush()
        return source
