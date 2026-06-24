from dataclasses import dataclass
from datetime import date
from uuid import UUID

from domain.entities.Lead import Lead
from domain.ports.ILeadRepository import ILeadRepository
from domain.value_objects.LeadStatus import LeadStatus
from infrastructure.external.FinanceClient import FinanceClient, PLAN_LEAD_QUOTA


@dataclass
class LeadDashboardOutput:
    leads: list[Lead]
    next_cursor: str | None
    has_more: bool
    used_this_cycle: int
    cycle_limit: int | None


class GetLeadDashboardUseCase:
    def __init__(self, lead_repo: ILeadRepository, finance_client: FinanceClient) -> None:
        self._lead_repo = lead_repo
        self._finance_client = finance_client

    async def execute(
        self,
        professional_id: UUID,
        status: LeadStatus | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> LeadDashboardOutput:
        leads, next_cursor = await self._lead_repo.list_for_professional(
            professional_id, status=status, cursor=cursor, limit=limit
        )
        cycle_start = date.today().replace(day=1)
        used = await self._lead_repo.count_cycle(professional_id, cycle_start)
        tier = await self._finance_client.get_subscription_tier(str(professional_id))
        quota = PLAN_LEAD_QUOTA.get(tier)
        return LeadDashboardOutput(
            leads=leads,
            next_cursor=next_cursor,
            has_more=next_cursor is not None,
            used_this_cycle=used,
            cycle_limit=quota,
        )
