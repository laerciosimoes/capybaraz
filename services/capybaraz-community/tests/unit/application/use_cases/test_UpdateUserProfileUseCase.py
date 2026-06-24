import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.UpdateUserProfileUseCase import UpdateUserProfileInput, UpdateUserProfileUseCase
from domain.entities.UserProfile import UserProfile


def _profile(**kwargs) -> UserProfile:
    return UserProfile(id=uuid4(), user_id=uuid4(), display_name="Original", **kwargs)


def _use_case(profile=None):
    profile_repo = AsyncMock()
    profile_repo.get_by_user_id = AsyncMock(return_value=profile)
    profile_repo.update = AsyncMock(side_effect=lambda p: p)
    return UpdateUserProfileUseCase(profile_repo), profile_repo


async def test_updates_display_name():
    profile = _profile()
    use_case, repo = _use_case(profile=profile)
    result = await use_case.execute(
        UpdateUserProfileInput(user_id=profile.user_id, display_name="Updated")
    )
    assert result.display_name == "Updated"
    repo.update.assert_awaited_once()


async def test_skips_fields_not_provided():
    profile = _profile(bio="My bio", avatar_url="https://example.com/img.jpg")
    use_case, _ = _use_case(profile=profile)
    result = await use_case.execute(UpdateUserProfileInput(user_id=profile.user_id, display_name="New Name"))
    assert result.bio == "My bio"
    assert result.avatar_url == "https://example.com/img.jpg"


async def test_updated_at_is_refreshed():
    profile = _profile()
    original_ts = profile.updated_at
    use_case, _ = _use_case(profile=profile)
    result = await use_case.execute(UpdateUserProfileInput(user_id=profile.user_id, display_name="X"))
    assert result.updated_at >= original_ts


async def test_raises_if_profile_not_found():
    use_case, _ = _use_case(profile=None)
    with pytest.raises(ValueError, match="Profile not found"):
        await use_case.execute(UpdateUserProfileInput(user_id=uuid4()))


async def test_updates_health_interests():
    profile = _profile(health_interests=["sleep"])
    use_case, _ = _use_case(profile=profile)
    result = await use_case.execute(
        UpdateUserProfileInput(user_id=profile.user_id, health_interests=["hrv", "sleep", "stress"])
    )
    assert result.health_interests == ["hrv", "sleep", "stress"]


async def test_updates_visibility():
    profile = _profile(is_public=True)
    use_case, _ = _use_case(profile=profile)
    result = await use_case.execute(UpdateUserProfileInput(user_id=profile.user_id, is_public=False))
    assert result.is_public is False


async def test_updates_bio_and_avatar_url():
    profile = _profile()
    use_case, _ = _use_case(profile=profile)
    result = await use_case.execute(
        UpdateUserProfileInput(
            user_id=profile.user_id,
            bio="I track HRV daily",
            avatar_url="https://cdn.example.com/avatar.jpg",
        )
    )
    assert result.bio == "I track HRV daily"
    assert result.avatar_url == "https://cdn.example.com/avatar.jpg"
