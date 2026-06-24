from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from domain.value_objects.ConsentPurpose import ConsentPurpose


class ConsentRequest(BaseModel):
    purpose: ConsentPurpose
    granted: bool
    ip_address: str | None = None
    user_agent: str | None = None


class ConsentResponse(BaseModel):
    purpose: ConsentPurpose
    granted: bool


class ConsentsResponse(BaseModel):
    consents: list[ConsentResponse]


class LGPDRequestResponse(BaseModel):
    request_id: UUID
    deadline_at: datetime
