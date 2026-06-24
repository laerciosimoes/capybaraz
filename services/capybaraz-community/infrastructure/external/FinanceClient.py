import os
from enum import Enum

import httpx


class SubscriptionTier(str, Enum):
    NONE = "NONE"
    STARTER = "STARTER"
    PRO = "PRO"
    CLINIC = "CLINIC"


PLAN_LEAD_QUOTA: dict[SubscriptionTier, int | None] = {
    SubscriptionTier.NONE: 0,
    SubscriptionTier.STARTER: 10,
    SubscriptionTier.PRO: 30,
    SubscriptionTier.CLINIC: None,
}

PLAN_ANNOUNCEMENT_QUOTA: dict[SubscriptionTier, int | None] = {
    SubscriptionTier.NONE: 0,
    SubscriptionTier.STARTER: 2,
    SubscriptionTier.PRO: 10,
    SubscriptionTier.CLINIC: None,
}


class FinanceClient:
    def __init__(self) -> None:
        self._base_url = os.getenv("FINANCE_SERVICE_URL", "http://biohacking-finance:8003")

    async def get_subscription_tier(self, user_id: str) -> SubscriptionTier:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self._base_url}/finance/subscriptions/{user_id}/active",
                    timeout=5.0,
                )
            except httpx.RequestError:
                return SubscriptionTier.NONE

        if response.status_code != 200:
            return SubscriptionTier.NONE

        data = response.json()
        tier = data.get("tier", "NONE").upper()
        return SubscriptionTier(tier) if tier in SubscriptionTier.__members__ else SubscriptionTier.NONE
