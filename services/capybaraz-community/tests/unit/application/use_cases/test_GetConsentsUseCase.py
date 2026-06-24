from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetConsentsUseCase import GetConsentsUseCase
from domain.value_objects.ConsentPurpose import ConsentPurpose


async def test_returns_consents_dict_for_user():
    repo = AsyncMock()
    consents = {
        ConsentPurpose.HEALTH_DATA_PROCESSING: True,
        ConsentPurpose.MARKETING_COMMUNICATIONS: False,
    }
    repo.get_current_consents = AsyncMock(return_value=consents)
    use_case = GetConsentsUseCase(repo)
    user_id = uuid4()
    result = await use_case.execute(user_id)
    assert result == consents
    repo.get_current_consents.assert_awaited_once_with(user_id)


async def test_returns_empty_dict_when_no_consents():
    repo = AsyncMock()
    repo.get_current_consents = AsyncMock(return_value={})
    use_case = GetConsentsUseCase(repo)
    result = await use_case.execute(uuid4())
    assert result == {}
