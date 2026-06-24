from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetAnnouncementsUseCase import GetAnnouncementsUseCase


async def test_returns_announcements_for_professional():
    repo = AsyncMock()
    repo.list_for_professional = AsyncMock(return_value=["ann1", "ann2"])
    use_case = GetAnnouncementsUseCase(repo)
    professional_id = uuid4()
    result = await use_case.execute(professional_id)
    assert result == ["ann1", "ann2"]
    repo.list_for_professional.assert_awaited_once_with(professional_id)


async def test_returns_empty_list_when_no_announcements():
    repo = AsyncMock()
    repo.list_for_professional = AsyncMock(return_value=[])
    use_case = GetAnnouncementsUseCase(repo)
    result = await use_case.execute(uuid4())
    assert result == []
