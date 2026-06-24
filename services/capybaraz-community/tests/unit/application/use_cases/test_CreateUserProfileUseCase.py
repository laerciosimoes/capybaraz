import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.CreateUserProfileUseCase import CreateUserProfileInput, CreateUserProfileUseCase
from domain.entities.UserProfile import UserProfile
from domain.value_objects.ConsentPurpose import ConsentPurpose


def _use_case(consents=None, existing_profile=None):
    profile_repo = AsyncMock()
    lgpd_repo = AsyncMock()
    profile_repo.create = AsyncMock(side_effect=lambda p: p)
    profile_repo.get_by_user_id = AsyncMock(return_value=existing_profile)
    lgpd_repo.get_current_consents = AsyncMock(return_value=consents or {})
    return CreateUserProfileUseCase(profile_repo, lgpd_repo), profile_repo, lgpd_repo


async def test_creates_profile_when_consent_granted():
    user_id = uuid4()
    use_case, repo, _ = _use_case(consents={ConsentPurpose.PLATFORM_USAGE: True})
    result = await use_case.execute(CreateUserProfileInput(user_id=user_id, display_name="Alice"))
    assert isinstance(result, UserProfile)
    assert result.user_id == user_id
    assert result.display_name == "Alice"
    repo.create.assert_awaited_once()


async def test_raises_if_no_lgpd_consent():
    use_case, repo, _ = _use_case(consents={})
    with pytest.raises(ValueError, match="LGPD platform_usage consent required"):
        await use_case.execute(CreateUserProfileInput(user_id=uuid4(), display_name="Bob"))
    repo.create.assert_not_awaited()


async def test_raises_if_consent_denied():
    use_case, repo, _ = _use_case(consents={ConsentPurpose.PLATFORM_USAGE: False})
    with pytest.raises(ValueError, match="LGPD platform_usage consent required"):
        await use_case.execute(CreateUserProfileInput(user_id=uuid4(), display_name="Carol"))
    repo.create.assert_not_awaited()


async def test_raises_if_profile_already_exists():
    existing = UserProfile(id=uuid4(), user_id=uuid4(), display_name="Existing")
    use_case, repo, _ = _use_case(
        consents={ConsentPurpose.PLATFORM_USAGE: True},
        existing_profile=existing,
    )
    with pytest.raises(ValueError, match="Profile already exists"):
        await use_case.execute(CreateUserProfileInput(user_id=uuid4(), display_name="Dup"))
    repo.create.assert_not_awaited()


async def test_health_interests_defaults_to_empty_list():
    use_case, _, _ = _use_case(consents={ConsentPurpose.PLATFORM_USAGE: True})
    result = await use_case.execute(CreateUserProfileInput(user_id=uuid4(), display_name="Eve"))
    assert result.health_interests == []


async def test_health_interests_passed_through():
    use_case, _, _ = _use_case(consents={ConsentPurpose.PLATFORM_USAGE: True})
    result = await use_case.execute(
        CreateUserProfileInput(user_id=uuid4(), display_name="Frank", health_interests=["sleep", "hrv"])
    )
    assert result.health_interests == ["sleep", "hrv"]
