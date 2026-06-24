from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.LGPDConsent import LGPDConsent
from domain.entities.LGPDRequest import LGPDRequest
from domain.value_objects.ConsentPurpose import ConsentPurpose


class ILGPDRepository(ABC):
    @abstractmethod
    async def record_consent(self, consent: LGPDConsent) -> LGPDConsent: ...

    @abstractmethod
    async def get_current_consents(self, user_id: UUID) -> dict[ConsentPurpose, bool]: ...

    @abstractmethod
    async def create_request(self, request: LGPDRequest) -> LGPDRequest: ...

    @abstractmethod
    async def get_pending_request(self, user_id: UUID, request_type: str) -> LGPDRequest | None: ...
