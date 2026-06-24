from uuid import UUID

from domain.ports.ILGPDRepository import ILGPDRepository
from domain.value_objects.ConsentPurpose import ConsentPurpose


class LeadEligibilityService:
    """Checks active lead_generation LGPD consent before allowing lead creation."""

    def __init__(self, lgpd_repo: ILGPDRepository) -> None:
        self._lgpd_repo = lgpd_repo

    async def is_eligible(self, user_id: UUID) -> bool:
        consents = await self._lgpd_repo.get_current_consents(user_id)
        return consents.get(ConsentPurpose.LEAD_GENERATION, False)
