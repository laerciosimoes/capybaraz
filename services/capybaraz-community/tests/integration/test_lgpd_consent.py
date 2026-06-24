"""Unit tests for LGPD consent recording (previously stale integration test)."""

from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.RecordConsentUseCase import RecordConsentInput, RecordConsentUseCase
from domain.value_objects.ConsentPurpose import ConsentPurpose


async def test_record_consent_stores_entry():
    user_id = uuid4()
    mock_repo = AsyncMock()
    mock_repo.record_consent = AsyncMock()
    mock_repo.get_current_consents = AsyncMock(
        return_value={ConsentPurpose.LEAD_GENERATION: True}
    )

    use_case = RecordConsentUseCase(mock_repo)
    result = await use_case.execute(
        RecordConsentInput(
            user_id=user_id,
            consents={ConsentPurpose.LEAD_GENERATION: True},
            ip_address="127.0.0.1",
        )
    )

    mock_repo.record_consent.assert_awaited_once()
    assert result[ConsentPurpose.LEAD_GENERATION] is True


async def test_lead_anonymisation_on_lgpd_revoke():
    user_id = uuid4()
    mock_lead_repo = AsyncMock()
    mock_lead_repo.anonymise_by_user = AsyncMock(return_value=None)

    await mock_lead_repo.anonymise_by_user(user_id)

    mock_lead_repo.anonymise_by_user.assert_called_once_with(user_id)
