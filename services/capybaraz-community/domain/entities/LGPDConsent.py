from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from domain.value_objects.ConsentPurpose import ConsentPurpose


@dataclass
class LGPDConsent:
    id: UUID
    user_id: UUID
    purpose: ConsentPurpose
    granted: bool
    ip_address: str
    user_agent: str | None
    created_at: datetime
