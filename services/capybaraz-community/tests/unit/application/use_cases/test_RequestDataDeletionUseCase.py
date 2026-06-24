import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.RequestDataDeletionUseCase import RequestDataDeletionOutput, RequestDataDeletionUseCase
from domain.entities.LGPDRequest import LGPDRequest


def _lgpd_request(user_id) -> LGPDRequest:
    deadline = datetime.utcnow() + timedelta(days=15)
    return LGPDRequest(
        id=uuid4(), user_id=user_id, type="DELETION", status="PENDING",
        requested_at=datetime.utcnow(), deadline_at=deadline,
    )


def _use_case(existing_request=None):
    lgpd_repo = AsyncMock()
    lgpd_repo.get_pending_request = AsyncMock(return_value=existing_request)
    lgpd_repo.create_request = AsyncMock(side_effect=lambda r: r)
    return RequestDataDeletionUseCase(lgpd_repo), lgpd_repo


async def test_creates_deletion_request():
    user_id = uuid4()
    use_case, repo = _use_case()
    result = await use_case.execute(user_id)
    assert isinstance(result, RequestDataDeletionOutput)
    assert result.request_id is not None
    repo.create_request.assert_awaited_once()


async def test_deletion_request_has_15_day_deadline():
    use_case, _ = _use_case()
    before = datetime.utcnow()
    result = await use_case.execute(uuid4())
    after = datetime.utcnow()
    min_deadline = before + timedelta(days=14, hours=23)
    max_deadline = after + timedelta(days=15, seconds=1)
    assert min_deadline <= result.deadline_at <= max_deadline


async def test_raises_if_pending_deletion_exists():
    user_id = uuid4()
    existing = _lgpd_request(user_id)
    use_case, repo = _use_case(existing_request=existing)
    with pytest.raises(ValueError, match="A pending deletion request already exists"):
        await use_case.execute(user_id)
    repo.create_request.assert_not_awaited()


async def test_checks_correct_request_type():
    use_case, repo = _use_case()
    await use_case.execute(uuid4())
    user_id_used, type_used = repo.get_pending_request.call_args[0]
    assert type_used == "DELETION"
