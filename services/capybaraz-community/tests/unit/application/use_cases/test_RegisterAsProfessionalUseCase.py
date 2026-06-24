import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.RegisterAsProfessionalUseCase import RegisterAsProfessionalInput, RegisterAsProfessionalUseCase
from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.VerificationStatus import VerificationStatus


def _existing_prof() -> ProfessionalProfile:
    return ProfessionalProfile(
        id=uuid4(), user_id=uuid4(), specialties=["medicina"],
        credential_number="CRM-000", credential_body=CredentialBody.CRM, credential_state="SP",
    )


def _use_case(existing=None):
    prof_repo = AsyncMock()
    prof_repo.get_by_user_id = AsyncMock(return_value=existing)
    prof_repo.create = AsyncMock(side_effect=lambda p: p)
    return RegisterAsProfessionalUseCase(prof_repo), prof_repo


def _input(**kwargs):
    defaults: dict = {"credential_state": "sp"}
    defaults.update(kwargs)
    return RegisterAsProfessionalInput(
        user_id=uuid4(),
        specialties=["medicina"],
        credential_number="CRM-12345",
        credential_body=CredentialBody.CRM,
        **defaults,
    )


async def test_creates_professional_profile():
    use_case, repo = _use_case()
    result = await use_case.execute(_input())
    assert isinstance(result, ProfessionalProfile)
    assert result.credential_body == CredentialBody.CRM
    repo.create.assert_awaited_once()


async def test_credential_state_uppercased():
    use_case, _ = _use_case()
    result = await use_case.execute(_input(credential_state="sp"))
    assert result.credential_state == "SP"


async def test_new_profile_starts_with_pending_verification():
    use_case, _ = _use_case()
    result = await use_case.execute(_input())
    assert result.verification_status == VerificationStatus.PENDING


async def test_raises_if_already_registered():
    use_case, repo = _use_case(existing=_existing_prof())
    with pytest.raises(ValueError, match="Professional profile already exists"):
        await use_case.execute(_input())
    repo.create.assert_not_awaited()


async def test_optional_website_and_linkedin_passed_through():
    use_case, _ = _use_case()
    result = await use_case.execute(_input(website="https://dr.com", linkedin="https://linkedin.com/in/dr"))
    assert result.website == "https://dr.com"
    assert result.linkedin == "https://linkedin.com/in/dr"
