import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.RegisterAnnouncementClickUseCase import RegisterAnnouncementClickUseCase
from domain.entities.Announcement import Announcement
from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.AnnouncementStatus import AnnouncementStatus
from domain.value_objects.AnnouncementType import AnnouncementType
from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus


def _announcement(**kwargs) -> Announcement:
    defaults: dict = {
        "status": AnnouncementStatus.ACTIVE,
        "external_url": "https://dr.com/book",
    }
    defaults.update(kwargs)
    return Announcement(
        id=uuid4(),
        professional_id=uuid4(),
        type=AnnouncementType.SERVICE,
        title="Consultation",
        content="Book now",
        **defaults,
    )


def _prof(**kwargs) -> ProfessionalProfile:
    defaults: dict = {
        "verification_status": VerificationStatus.VERIFIED,
        "subscription_tier": SubscriptionTier.PRO,
    }
    defaults.update(kwargs)
    return ProfessionalProfile(
        id=uuid4(), user_id=uuid4(), specialties=["medicina"],
        credential_number="CRM-111", credential_body=CredentialBody.CRM, credential_state="SP",
        **defaults,
    )


def _use_case(announcement=None, prof=None, lead_eligible=False, cycle_used=0):
    announcement_repo = AsyncMock()
    lead_repo = AsyncMock()
    prof_repo = AsyncMock()
    eligibility_svc = AsyncMock(spec=LeadEligibilityService)

    announcement_repo.get_by_id = AsyncMock(return_value=announcement)
    announcement_repo.increment_clicks = AsyncMock()
    prof_repo.get_by_user_id = AsyncMock(return_value=prof)
    lead_repo.create = AsyncMock()
    lead_repo.count_cycle = AsyncMock(return_value=cycle_used)
    eligibility_svc.is_eligible = AsyncMock(return_value=lead_eligible)

    use_case = RegisterAnnouncementClickUseCase(announcement_repo, lead_repo, prof_repo, eligibility_svc)
    return use_case, announcement_repo, lead_repo


async def test_increments_clicks_on_active_announcement():
    ann = _announcement()
    use_case, announcement_repo, _ = _use_case(announcement=ann)
    await use_case.execute(ann.id, clicking_user_id=None)
    announcement_repo.increment_clicks.assert_awaited_once_with(ann.id)


async def test_raises_if_announcement_not_found():
    use_case, _, _ = _use_case(announcement=None)
    with pytest.raises(ValueError, match="Announcement not found or not active"):
        await use_case.execute(uuid4(), clicking_user_id=None)


async def test_raises_if_announcement_inactive():
    ann = _announcement(status=AnnouncementStatus.PAUSED)
    use_case, _, _ = _use_case(announcement=ann)
    with pytest.raises(ValueError, match="Announcement not found or not active"):
        await use_case.execute(ann.id, clicking_user_id=None)


async def test_returns_external_url():
    ann = _announcement(external_url="https://booking.example.com")
    use_case, _, _ = _use_case(announcement=ann)
    result = await use_case.execute(ann.id, clicking_user_id=None)
    assert result == "https://booking.example.com"


async def test_skips_lead_for_anonymous_click():
    ann = _announcement()
    use_case, _, lead_repo = _use_case(announcement=ann)
    await use_case.execute(ann.id, clicking_user_id=None)
    lead_repo.create.assert_not_awaited()


async def test_creates_lead_for_authenticated_eligible_click():
    ann = _announcement()
    prof = _prof()
    use_case, _, lead_repo = _use_case(announcement=ann, prof=prof, lead_eligible=True, cycle_used=0)
    await use_case.execute(ann.id, clicking_user_id=uuid4())
    lead_repo.create.assert_awaited_once()


async def test_skips_lead_when_not_eligible():
    ann = _announcement()
    prof = _prof()
    use_case, _, lead_repo = _use_case(announcement=ann, prof=prof, lead_eligible=False)
    await use_case.execute(ann.id, clicking_user_id=uuid4())
    lead_repo.create.assert_not_awaited()


async def test_skips_lead_when_quota_exhausted():
    ann = _announcement()
    prof = _prof(subscription_tier=SubscriptionTier.PRO)
    use_case, _, lead_repo = _use_case(announcement=ann, prof=prof, lead_eligible=True, cycle_used=30)
    await use_case.execute(ann.id, clicking_user_id=uuid4())
    lead_repo.create.assert_not_awaited()
