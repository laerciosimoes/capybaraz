from datetime import date
from uuid import UUID, uuid4

from domain.entities.Lead import Lead
from domain.ports.IAnnouncementRepository import IAnnouncementRepository
from domain.ports.ILeadRepository import ILeadRepository
from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.AnnouncementStatus import AnnouncementStatus
from domain.value_objects.LeadSource import LeadSource
from domain.value_objects.SubscriptionTier import SubscriptionTier
from infrastructure.external.FinanceClient import PLAN_LEAD_QUOTA, SubscriptionTier as FinanceTier
from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository


class RegisterAnnouncementClickUseCase:
    def __init__(
        self,
        announcement_repo: IAnnouncementRepository,
        lead_repo: ILeadRepository,
        prof_repo: IProfessionalProfileRepository,
        lead_eligibility: LeadEligibilityService,
    ) -> None:
        self._announcement_repo = announcement_repo
        self._lead_repo = lead_repo
        self._prof_repo = prof_repo
        self._lead_eligibility = lead_eligibility

    async def execute(self, announcement_id: UUID, clicking_user_id: UUID | None) -> str | None:
        announcement = await self._announcement_repo.get_by_id(announcement_id)
        if not announcement or announcement.status != AnnouncementStatus.ACTIVE:
            raise ValueError("Announcement not found or not active")

        await self._announcement_repo.increment_clicks(announcement_id)

        if clicking_user_id:
            prof = await self._prof_repo.get_by_user_id(announcement.professional_id)
            if prof and prof.subscription_tier != SubscriptionTier.NONE:
                finance_tier = FinanceTier(prof.subscription_tier.value)
                quota = PLAN_LEAD_QUOTA.get(finance_tier, 0)
                cycle_start = date.today().replace(day=1)
                used = await self._lead_repo.count_cycle(announcement.professional_id, cycle_start)
                eligible = await self._lead_eligibility.is_eligible(clicking_user_id)

                if eligible and (quota is None or used < quota):
                    lead = Lead(
                        id=uuid4(),
                        professional_id=announcement.professional_id,
                        user_id=clicking_user_id,
                        announcement_id=announcement_id,
                        source=LeadSource.ANNOUNCEMENT_CLICK,
                        cycle_start=cycle_start,
                    )
                    await self._lead_repo.create(lead)

        return announcement.external_url
