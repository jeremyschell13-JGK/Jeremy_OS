"""Business logic for the Knowledge Base module."""

from __future__ import annotations

from app.models.knowledge_article import KnowledgeArticle
from app.repositories.knowledge_repository import KnowledgeArticleRepository
from app.services.activity_log_service import ActivityLogService


class KnowledgeService:
    """Coordinates knowledge-article CRUD, tagging, and search."""

    def __init__(
        self,
        repository: KnowledgeArticleRepository | None = None,
        activity_log: ActivityLogService | None = None,
    ) -> None:
        self._repo = repository or KnowledgeArticleRepository()
        self._activity = activity_log or ActivityLogService()

    def create_article(
        self, title: str, category: str = "General", content_markdown: str = "", tags: str = ""
    ) -> KnowledgeArticle:
        """Create a new knowledge base article."""
        if not title.strip():
            raise ValueError("Article title cannot be empty.")
        article = KnowledgeArticle(
            title=title.strip(), category=category, content_markdown=content_markdown, tags=tags.strip() or None
        )
        created = self._repo.add(article)
        self._activity.log(
            module="Knowledge Base", action="create", summary=f"Created article '{created.title}'",
            entity_type="KnowledgeArticle", entity_id=created.id,
        )
        return created

    def update_article(self, article: KnowledgeArticle) -> KnowledgeArticle:
        """Persist changes to an existing article."""
        return self._repo.update(article)

    def toggle_pin(self, article_id: int) -> KnowledgeArticle | None:
        """Toggle the pinned state of an article."""
        article = self._repo.get_by_id(article_id)
        if article is None:
            return None
        article.is_pinned = not article.is_pinned
        return self._repo.update(article)

    def delete_article(self, article_id: int) -> bool:
        """Permanently delete an article."""
        article = self._repo.get_by_id(article_id)
        title = article.title if article else f"#{article_id}"
        deleted = self._repo.delete(article_id)
        if deleted:
            self._activity.log(
                module="Knowledge Base", action="delete", summary=f"Deleted article '{title}'",
                entity_type="KnowledgeArticle", entity_id=article_id,
            )
        return deleted

    def get_all_articles(self) -> list[KnowledgeArticle]:
        """All articles, pinned first, most recently updated next."""
        return self._repo.get_all_sorted()

    def get_by_category(self, category: str) -> list[KnowledgeArticle]:
        """All articles in a specific category."""
        return self._repo.get_by_category(category)

    def search(self, query: str) -> list[KnowledgeArticle]:
        """Search articles by title/content/tags substring."""
        return self._repo.search(query)
