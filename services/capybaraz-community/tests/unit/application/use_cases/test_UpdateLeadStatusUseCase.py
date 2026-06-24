import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.UpdateLeadStatusUseCase import UpdateLeadStatusUseCase
from domain.value_objects.LeadStatus import LeadStatus


def _use_case():
    lead_repo = AsyncMock()
    lead_repo.update_status = AsyncMock()
    return UpdateLeadStatusUseCase(lead_repo), lead_repo


async def test_raises_on_anonymous_status():
    use_case, repo = _use_case()
    with pytest.raises(ValueError, match="Cannot manually set lead status to ANONYMOUS"):
        await use_case.execute(uuid4(), uuid4(), LeadStatus.ANONYMOUS)
    repo.update_status.assert_not_awaited()


async def test_updates_to_contacted():
    use_case, repo = _use_case()
    lead_id = uuid4()
    prof_id = uuid4()
    await use_case.execute(lead_id, prof_id, LeadStatus.CONTACTED)
    repo.update_status.assert_awaited_once_with(lead_id, prof_id, LeadStatus.CONTACTED)


async def test_updates_to_viewed():
    use_case, repo = _use_case()
    lead_id = uuid4()
    prof_id = uuid4()
    await use_case.execute(lead_id, prof_id, LeadStatus.VIEWED)
    repo.update_status.assert_awaited_once_with(lead_id, prof_id, LeadStatus.VIEWED)


async def test_updates_to_new():
    use_case, repo = _use_case()
    await use_case.execute(uuid4(), uuid4(), LeadStatus.NEW)
    repo.update_status.assert_awaited_once()
