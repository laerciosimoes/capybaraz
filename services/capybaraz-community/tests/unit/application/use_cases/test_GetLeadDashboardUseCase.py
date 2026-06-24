from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetLeadDashboardUseCase import GetLeadDashboardUseCase
from domain.value_objects.LeadStatus import LeadStatus
from domain.value_objects.SubscriptionTier import SubscriptionTier


def _mocks(leads=None, next_cursor=None, used=0, tier=SubscriptionTier.PRO):
    lead_repo = AsyncMock()
    lead_repo.list_for_professional = AsyncMock(return_value=(leads or [], next_cursor))
    lead_repo.count_cycle = AsyncMock(return_value=used)
    finance_client = AsyncMock()
    finance_client.get_subscription_tier = AsyncMock(return_value=tier)
    return lead_repo, finance_client


async def test_returns_dashboard_with_leads_and_quota():
    lead_repo, finance_client = _mocks(leads=["lead1", "lead2"], used=2, tier=SubscriptionTier.PRO)
    use_case = GetLeadDashboardUseCase(lead_repo, finance_client)
    result = await use_case.execute(professional_id=uuid4())
    assert result.leads == ["lead1", "lead2"]
    assert result.used_this_cycle == 2
    assert result.cycle_limit == 30  # PRO quota
    assert result.has_more is False


async def test_has_more_true_when_next_cursor_present():
    lead_repo, finance_client = _mocks(next_cursor="abc123")
    use_case = GetLeadDashboardUseCase(lead_repo, finance_client)
    result = await use_case.execute(professional_id=uuid4())
    assert result.has_more is True
    assert result.next_cursor == "abc123"


async def test_clinic_tier_returns_none_quota():
    lead_repo, finance_client = _mocks(tier=SubscriptionTier.CLINIC)
    use_case = GetLeadDashboardUseCase(lead_repo, finance_client)
    result = await use_case.execute(professional_id=uuid4())
    assert result.cycle_limit is None


async def test_passes_status_and_cursor_to_repo():
    professional_id = uuid4()
    lead_repo, finance_client = _mocks()
    use_case = GetLeadDashboardUseCase(lead_repo, finance_client)
    await use_case.execute(
        professional_id=professional_id,
        status=LeadStatus.NEW,
        cursor="cursor_token",
        limit=5,
    )
    lead_repo.list_for_professional.assert_awaited_once_with(
        professional_id, status=LeadStatus.NEW, cursor="cursor_token", limit=5
    )
