import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.VerifyProfessionalUseCase import VerifyProfessionalInput, VerifyProfessionalUseCase
from domain.value_objects.VerificationStatus import VerificationStatus


def _use_case():
    prof_repo = AsyncMock()
    prof_repo.update_verification_status = AsyncMock()
    return VerifyProfessionalUseCase(prof_repo), prof_repo


async def test_approve_sets_verified_status():
    use_case, repo = _use_case()
    profile_id = uuid4()
    await use_case.execute(VerifyProfessionalInput(profile_id=profile_id, approve=True))
    repo.update_verification_status.assert_awaited_once_with(
        profile_id, VerificationStatus.VERIFIED, rejection_reason=None
    )


async def test_reject_sets_rejected_status_with_reason():
    use_case, repo = _use_case()
    profile_id = uuid4()
    await use_case.execute(VerifyProfessionalInput(
        profile_id=profile_id, approve=False, rejection_reason="Invalid CRM number"
    ))
    repo.update_verification_status.assert_awaited_once_with(
        profile_id, VerificationStatus.REJECTED, rejection_reason="Invalid CRM number"
    )


async def test_raises_if_rejection_has_no_reason():
    use_case, repo = _use_case()
    with pytest.raises(ValueError, match="Rejection reason required"):
        await use_case.execute(VerifyProfessionalInput(profile_id=uuid4(), approve=False))
    repo.update_verification_status.assert_not_awaited()
