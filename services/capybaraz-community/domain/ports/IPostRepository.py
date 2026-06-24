from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.Post import Post
from domain.value_objects.PostStatus import PostStatus


class IPostRepository(ABC):
    @abstractmethod
    async def create(self, post: Post) -> Post: ...

    @abstractmethod
    async def get_by_id(self, post_id: UUID) -> Post | None: ...

    @abstractmethod
    async def get_feed_preview(self, limit: int = 10) -> list[Post]: ...

    @abstractmethod
    async def get_feed_page(self, cursor: str | None, limit: int) -> tuple[list[Post], str | None]: ...

    @abstractmethod
    async def update_counts(
        self,
        post_id: UUID,
        *,
        likes_delta: int = 0,
        comments_delta: int = 0,
        answers_delta: int = 0,
        has_professional_answer: bool | None = None,
    ) -> None: ...

    @abstractmethod
    async def update_feed_score(self, post_id: UUID, score: float) -> None: ...

    @abstractmethod
    async def update_status(self, post_id: UUID, status: PostStatus) -> None: ...
