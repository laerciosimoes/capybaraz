import pytest
from datetime import datetime
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetUserProfileUseCase import GetUserProfileUseCase
from domain.entities.UserProfile import UserProfile


def _profile(**kwargs) -> UserProfile:
    return UserProfile(id=uuid4(), user_id=uuid4(), display_name="Alice", **kwargs)


def _use_case(profile=None):
    profile_repo = AsyncMock()
    profile_repo.get_by_user_id = AsyncMock(return_value=profile)
    return GetUserProfileUseCase(profile_repo)


async def test_returns_public_profile():
    profile = _profile(is_public=True)
    use_case = _use_case(profile=profile)
    result = await use_case.execute(profile.user_id)
    assert result is profile


async def test_raises_if_profile_not_found():
    use_case = _use_case(profile=None)
    with pytest.raises(ValueError, match="Profile not found"):
        await use_case.execute(uuid4())


async def test_raises_if_profile_soft_deleted():
    profile = _profile(deleted_at=datetime.utcnow())
    use_case = _use_case(profile=profile)
    with pytest.raises(ValueError, match="Profile not found"):
        await use_case.execute(profile.user_id)


async def test_raises_if_private_profile_accessed_by_other_user():
    profile = _profile(is_public=False)
    use_case = _use_case(profile=profile)
    with pytest.raises(PermissionError, match="Profile is private"):
        await use_case.execute(profile.user_id, requester_id=uuid4())


async def test_owner_can_access_own_private_profile():
    profile = _profile(is_public=False)
    use_case = _use_case(profile=profile)
    result = await use_case.execute(profile.user_id, requester_id=profile.user_id)
    assert result is profile


async def test_public_profile_accessible_without_requester():
    profile = _profile(is_public=True)
    use_case = _use_case(profile=profile)
    result = await use_case.execute(profile.user_id)
    assert result is profile
