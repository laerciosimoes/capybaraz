from abc import ABC, abstractmethod
from uuid import UUID


class ILikeRepository(ABC):
    @abstractmethod
    async def like(self, user_id: UUID, post_id: UUID) -> bool:
        """Returns True if a new like was created, False if already liked."""
        ...

    @abstractmethod
    async def unlike(self, user_id: UUID, post_id: UUID) -> bool:
        """Returns True if a like was removed, False if it didn't exist."""
        ...

    @abstractmethod
    async def has_liked(self, user_id: UUID, post_id: UUID) -> bool: ...
