from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.Comment import Comment


class ICommentRepository(ABC):
    @abstractmethod
    async def create(self, comment: Comment) -> Comment: ...

    @abstractmethod
    async def get_by_post_id(self, post_id: UUID, limit: int = 50) -> list[Comment]: ...
