from abc import ABC, abstractmethod
from datetime import date
from uuid import UUID

from domain.entities.Lead import Lead
from domain.value_objects.LeadStatus import LeadStatus


class ILeadRepository(ABC):
    @abstractmethod
    async def create(self, lead: Lead) -> Lead: ...

    @abstractmethod
    async def count_cycle(self, professional_id: UUID, cycle_start: date) -> int: ...

    @abstractmethod
    async def list_for_professional(
        self,
        professional_id: UUID,
        status: LeadStatus | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> tuple[list[Lead], str | None]: ...

    @abstractmethod
    async def update_status(self, lead_id: UUID, professional_id: UUID, status: LeadStatus) -> None: ...

    @abstractmethod
    async def anonymise_by_user(self, user_id: UUID) -> None: ...
