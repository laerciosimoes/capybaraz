from uuid import UUID

from domain.ports.ILeadRepository import ILeadRepository
from domain.value_objects.LeadStatus import LeadStatus


class UpdateLeadStatusUseCase:
    def __init__(self, lead_repo: ILeadRepository) -> None:
        self._lead_repo = lead_repo

    async def execute(self, lead_id: UUID, professional_id: UUID, status: LeadStatus) -> None:
        if status == LeadStatus.ANONYMOUS:
            raise ValueError("Cannot manually set lead status to ANONYMOUS")
        await self._lead_repo.update_status(lead_id, professional_id, status)
