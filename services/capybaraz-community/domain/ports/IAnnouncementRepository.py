from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.Announcement import Announcement
from domain.value_objects.AnnouncementStatus import AnnouncementStatus


class IAnnouncementRepository(ABC):
    @abstractmethod
    async def create(self, announcement: Announcement) -> Announcement: ...

    @abstractmethod
    async def get_by_id(self, announcement_id: UUID) -> Announcement | None: ...

    @abstractmethod
    async def list_for_professional(self, professional_id: UUID) -> list[Announcement]: ...

    @abstractmethod
    async def count_cycle(self, professional_id: UUID, cycle_start) -> int: ...

    @abstractmethod
    async def increment_clicks(self, announcement_id: UUID) -> None: ...

    @abstractmethod
    async def list_active_sample(self, limit: int = 5) -> list[Announcement]: ...
