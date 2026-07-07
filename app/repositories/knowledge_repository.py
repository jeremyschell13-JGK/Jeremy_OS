"""Repository for KnowledgeArticle entities."""

from __future__ import annotations

from sqlalchemy import select

from app.models.knowledge_article import KnowledgeArticle
from app.repositories.base_repository import BaseRepository


class KnowledgeArticleRepository(BaseRepository[KnowledgeArticle]):
    """Data access for the Knowledge Base."""

    def __init__(self) -> None:
        super().__init__(KnowledgeArticle)

    def get_all_sorted(self) -> list[KnowledgeArticle]:
        """All articles, pinned first, then most recently updated."""
        session = self._session()
        try:
            stmt = select(KnowledgeArticle).order_by(
                KnowledgeArticle.is_pinned.desc(), KnowledgeArticle.updated_at.desc()
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def get_by_category(self, category: str) -> list[KnowledgeArticle]:
        """All articles in a given category."""
        session = self._session()
        try:
            stmt = (
                select(KnowledgeArticle)
                .where(KnowledgeArticle.category == category)
                .order_by(KnowledgeArticle.updated_at.desc())
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()

    def search(self, query: str) -> list[KnowledgeArticle]:
        """Case-insensitive search over title, content, and tags."""
        session = self._session()
        try:
            like_pattern = f"%{query.lower()}%"
            stmt = select(KnowledgeArticle).where(
                (KnowledgeArticle.title.ilike(like_pattern))
                | (KnowledgeArticle.content_markdown.ilike(like_pattern))
                | (KnowledgeArticle.tags.ilike(like_pattern))
            )
            return list(session.scalars(stmt).all())
        finally:
            session.close()
