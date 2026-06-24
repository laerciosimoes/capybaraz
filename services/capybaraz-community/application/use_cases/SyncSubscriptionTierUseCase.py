from uuid import UUID

from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.value_objects.SubscriptionTier import SubscriptionTier
from infrastructure.external.FinanceClient import FinanceClient


class SyncSubscriptionTierUseCase:
    def __init__(
        self,
        prof_repo: IProfessionalProfileRepository,
        finance_client: FinanceClient,
    ) -> None:
        self._prof_repo = prof_repo
        self._finance_client = finance_client

    async def execute(self, user_id: UUID) -> SubscriptionTier:
        tier = await self._finance_client.get_subscription_tier(str(user_id))
        domain_tier = SubscriptionTier(tier.value)
        await self._prof_repo.update_subscription_tier(user_id, domain_tier)
        return domain_tier
