from dataclasses import dataclass
from uuid import UUID, uuid4
from datetime import datetime

from domain.entities.LGPDConsent import LGPDConsent
from domain.ports.ILGPDRepository import ILGPDRepository
from domain.value_objects.ConsentPurpose import ConsentPurpose


@dataclass
class RecordConsentInput:
    user_id: UUID
    consents: dict[ConsentPurpose, bool]
    ip_address: str
    user_agent: str | None = None


class RecordConsentUseCase:
    def __init__(self, lgpd_repo: ILGPDRepository) -> None:
        self._lgpd_repo = lgpd_repo

    async def execute(self, input: RecordConsentInput) -> dict[ConsentPurpose, bool]:
        for purpose, granted in input.consents.items():
            consent = LGPDConsent(
                id=uuid4(),
                user_id=input.user_id,
                purpose=purpose,
                granted=granted,
                ip_address=input.ip_address,
                user_agent=input.user_agent,
                created_at=datetime.utcnow(),
            )
            await self._lgpd_repo.record_consent(consent)
        return await self._lgpd_repo.get_current_consents(input.user_id)
