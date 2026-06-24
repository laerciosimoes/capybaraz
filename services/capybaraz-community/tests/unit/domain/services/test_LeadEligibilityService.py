from unittest.mock import AsyncMock
from uuid import uuid4

from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.ConsentPurpose import ConsentPurpose


def _service(consents: dict) -> LeadEligibilityService:
    lgpd_repo = AsyncMock()
    lgpd_repo.get_current_consents = AsyncMock(return_value=consents)
    return LeadEligibilityService(lgpd_repo)


async def test_eligible_when_lead_generation_consent_granted():
    svc = _service({ConsentPurpose.LEAD_GENERATION: True})
    assert await svc.is_eligible(uuid4()) is True


async def test_not_eligible_when_consent_denied():
    svc = _service({ConsentPurpose.LEAD_GENERATION: False})
    assert await svc.is_eligible(uuid4()) is False


async def test_not_eligible_when_consent_absent():
    svc = _service({})
    assert await svc.is_eligible(uuid4()) is False


async def test_not_eligible_when_only_other_purposes_granted():
    svc = _service({
        ConsentPurpose.PLATFORM_USAGE: True,
        ConsentPurpose.MARKETING_COMMUNICATIONS: True,
    })
    assert await svc.is_eligible(uuid4()) is False
