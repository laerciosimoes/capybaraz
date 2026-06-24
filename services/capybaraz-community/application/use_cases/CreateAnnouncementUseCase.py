from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID, uuid4

from domain.entities.Announcement import Announcement
from domain.ports.IAnnouncementRepository import IAnnouncementRepository
from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.value_objects.AnnouncementType import AnnouncementType
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus
from infrastructure.external.FinanceClient import SubscriptionTier as FinanceTier

PLAN_ANNOUNCEMENT_QUOTA: dict[FinanceTier, int | None] = {
    FinanceTier.STARTER: 2,
    FinanceTier.PRO: 10,
    FinanceTier.CLINIC: None,
}


@dataclass
class CreateAnnouncementInput:
    professional_user_id: UUID
    type: AnnouncementType
    title: str
    content: str
    external_url: str | None = None
    expires_at: datetime | None = None


class CreateAnnouncementUseCase:
    def __init__(
        self,
        announcement_repo: IAnnouncementRepository,
        prof_repo: IProfessionalProfileRepository,
    ) -> None:
        self._announcement_repo = announcement_repo
        self._prof_repo = prof_repo

    async def execute(self, input: CreateAnnouncementInput) -> Announcement:
        prof = await self._prof_repo.get_by_user_id(input.professional_user_id)
        if not prof:
            raise PermissionError("Professional profile not found")
        if prof.verification_status != VerificationStatus.VERIFIED:
            raise PermissionError("Professional must be verified to create announcements")
        if prof.subscription_tier == SubscriptionTier.NONE:
            raise PermissionError("Active subscription required to create announcements")

        finance_tier = FinanceTier(prof.subscription_tier.value)
        quota = PLAN_ANNOUNCEMENT_QUOTA.get(finance_tier, 0)
        cycle_start = date.today().replace(day=1)
        used = await self._announcement_repo.count_cycle(input.professional_user_id, cycle_start)

        if quota is not None and used >= quota:
            raise PermissionError(f"Announcement quota exceeded for this billing cycle ({quota} max)")

        announcement = Announcement(
            id=uuid4(),
            professional_id=input.professional_user_id,
            type=input.type,
            title=input.title,
            content=input.content,
            external_url=input.external_url,
            cycle_start=cycle_start,
            expires_at=input.expires_at,
        )
        return await self._announcement_repo.create(announcement)
