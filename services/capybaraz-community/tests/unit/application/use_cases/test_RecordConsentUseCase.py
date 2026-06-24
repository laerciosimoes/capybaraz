from unittest.mock import AsyncMock, call
from uuid import uuid4

from application.use_cases.RecordConsentUseCase import RecordConsentInput, RecordConsentUseCase
from domain.value_objects.ConsentPurpose import ConsentPurpose


def _use_case(current_consents=None):
    lgpd_repo = AsyncMock()
    lgpd_repo.record_consent = AsyncMock()
    lgpd_repo.get_current_consents = AsyncMock(return_value=current_consents or {})
    return RecordConsentUseCase(lgpd_repo), lgpd_repo


async def test_records_one_consent_entry():
    use_case, repo = _use_case()
    await use_case.execute(RecordConsentInput(
        user_id=uuid4(),
        consents={ConsentPurpose.LEAD_GENERATION: True},
        ip_address="127.0.0.1",
    ))
    repo.record_consent.assert_awaited_once()


async def test_records_all_consent_entries_for_multiple_purposes():
    use_case, repo = _use_case()
    await use_case.execute(RecordConsentInput(
        user_id=uuid4(),
        consents={
            ConsentPurpose.LEAD_GENERATION: True,
            ConsentPurpose.PLATFORM_USAGE: True,
            ConsentPurpose.MARKETING_COMMUNICATIONS: False,
        },
        ip_address="10.0.0.1",
    ))
    assert repo.record_consent.await_count == 3


async def test_records_revocation_with_granted_false():
    use_case, repo = _use_case()
    user_id = uuid4()
    await use_case.execute(RecordConsentInput(
        user_id=user_id,
        consents={ConsentPurpose.MARKETING_COMMUNICATIONS: False},
        ip_address="10.0.0.2",
    ))
    repo.record_consent.assert_awaited_once()
    saved_consent = repo.record_consent.call_args[0][0]
    assert saved_consent.granted is False
    assert saved_consent.user_id == user_id


async def test_returns_current_consents_dict():
    expected = {ConsentPurpose.PLATFORM_USAGE: True, ConsentPurpose.LEAD_GENERATION: False}
    use_case, _ = _use_case(current_consents=expected)
    result = await use_case.execute(RecordConsentInput(
        user_id=uuid4(),
        consents={ConsentPurpose.PLATFORM_USAGE: True},
        ip_address="127.0.0.1",
    ))
    assert result == expected


async def test_consent_entity_carries_ip_and_user_agent():
    use_case, repo = _use_case()
    await use_case.execute(RecordConsentInput(
        user_id=uuid4(),
        consents={ConsentPurpose.PLATFORM_USAGE: True},
        ip_address="192.168.1.1",
        user_agent="Mozilla/5.0",
    ))
    saved = repo.record_consent.call_args[0][0]
    assert saved.ip_address == "192.168.1.1"
    assert saved.user_agent == "Mozilla/5.0"
