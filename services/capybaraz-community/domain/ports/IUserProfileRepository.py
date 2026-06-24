from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.UserProfile import UserProfile


class IUserProfileRepository(ABC):
    @abstractmethod
    async def create(self, profile: UserProfile) -> UserProfile: ...

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> UserProfile | None: ...

    @abstractmethod
    async def update(self, profile: UserProfile) -> UserProfile: ...

    @abstractmethod
    async def soft_delete(self, user_id: UUID) -> None: ...
