from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.SyncSubscriptionTierUseCase import SyncSubscriptionTierUseCase
from domain.value_objects.SubscriptionTier import SubscriptionTier


async def test_syncs_pro_tier():
    prof_repo = AsyncMock()
    finance_client = AsyncMock()
    finance_client.get_subscription_tier = AsyncMock(return_value=SubscriptionTier.PRO)
    use_case = SyncSubscriptionTierUseCase(prof_repo, finance_client)
    user_id = uuid4()
    result = await use_case.execute(user_id)
    assert result == SubscriptionTier.PRO
    finance_client.get_subscription_tier.assert_awaited_once_with(str(user_id))
    prof_repo.update_subscription_tier.assert_awaited_once_with(user_id, SubscriptionTier.PRO)


async def test_syncs_clinic_tier():
    prof_repo = AsyncMock()
    finance_client = AsyncMock()
    finance_client.get_subscription_tier = AsyncMock(return_value=SubscriptionTier.CLINIC)
    use_case = SyncSubscriptionTierUseCase(prof_repo, finance_client)
    result = await use_case.execute(uuid4())
    assert result == SubscriptionTier.CLINIC


async def test_syncs_none_tier_when_no_subscription():
    prof_repo = AsyncMock()
    finance_client = AsyncMock()
    finance_client.get_subscription_tier = AsyncMock(return_value=SubscriptionTier.NONE)
    use_case = SyncSubscriptionTierUseCase(prof_repo, finance_client)
    result = await use_case.execute(uuid4())
    assert result == SubscriptionTier.NONE
