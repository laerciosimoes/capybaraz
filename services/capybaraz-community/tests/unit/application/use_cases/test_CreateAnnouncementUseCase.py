import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.CreateAnnouncementUseCase import CreateAnnouncementInput, CreateAnnouncementUseCase
from domain.entities.Announcement import Announcement
from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.value_objects.AnnouncementType import AnnouncementType
from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus


def _prof(**kwargs) -> ProfessionalProfile:
    defaults: dict = {
        "verification_status": VerificationStatus.VERIFIED,
        "subscription_tier": SubscriptionTier.STARTER,
    }
    defaults.update(kwargs)
    return ProfessionalProfile(
        id=uuid4(), user_id=uuid4(), specialties=["medicina"],
        credential_number="CRM-111", credential_body=CredentialBody.CRM, credential_state="SP",
        **defaults,
    )


def _use_case(prof=None, cycle_used=0):
    announcement_repo = AsyncMock()
    prof_repo = AsyncMock()
    prof_repo.get_by_user_id = AsyncMock(return_value=prof)
    announcement_repo.count_cycle = AsyncMock(return_value=cycle_used)
    announcement_repo.create = AsyncMock(side_effect=lambda a: a)
    return CreateAnnouncementUseCase(announcement_repo, prof_repo), announcement_repo, prof_repo


def _input(prof: ProfessionalProfile) -> CreateAnnouncementInput:
    return CreateAnnouncementInput(
        professional_user_id=prof.user_id,
        type=AnnouncementType.SERVICE,
        title="Telemedicine Consultation",
        content="Book your slot today.",
    )


async def test_creates_announcement_when_verified_and_under_quota():
    prof = _prof(subscription_tier=SubscriptionTier.STARTER)
    use_case, repo, _ = _use_case(prof=prof, cycle_used=1)
    result = await use_case.execute(_input(prof))
    assert isinstance(result, Announcement)
    repo.create.assert_awaited_once()


async def test_raises_if_professional_not_found():
    use_case, _, _ = _use_case(prof=None)
    with pytest.raises(PermissionError, match="Professional profile not found"):
        await use_case.execute(CreateAnnouncementInput(
            professional_user_id=uuid4(), type=AnnouncementType.SERVICE,
            title="T", content="C",
        ))


async def test_raises_if_not_verified():
    prof = _prof(verification_status=VerificationStatus.PENDING)
    use_case, _, _ = _use_case(prof=prof)
    with pytest.raises(PermissionError, match="must be verified"):
        await use_case.execute(_input(prof))


async def test_raises_if_no_subscription():
    prof = _prof(subscription_tier=SubscriptionTier.NONE)
    use_case, _, _ = _use_case(prof=prof)
    with pytest.raises(PermissionError, match="Active subscription required"):
        await use_case.execute(_input(prof))


async def test_raises_if_starter_quota_exceeded():
    prof = _prof(subscription_tier=SubscriptionTier.STARTER)
    use_case, repo, _ = _use_case(prof=prof, cycle_used=2)
    with pytest.raises(PermissionError, match="quota exceeded"):
        await use_case.execute(_input(prof))
    repo.create.assert_not_awaited()


async def test_raises_if_pro_quota_exceeded():
    prof = _prof(subscription_tier=SubscriptionTier.PRO)
    use_case, repo, _ = _use_case(prof=prof, cycle_used=10)
    with pytest.raises(PermissionError, match="quota exceeded"):
        await use_case.execute(_input(prof))
    repo.create.assert_not_awaited()


async def test_clinic_tier_has_no_quota_limit():
    prof = _prof(subscription_tier=SubscriptionTier.CLINIC)
    use_case, repo, _ = _use_case(prof=prof, cycle_used=999)
    result = await use_case.execute(_input(prof))
    assert isinstance(result, Announcement)
    repo.create.assert_awaited_once()
