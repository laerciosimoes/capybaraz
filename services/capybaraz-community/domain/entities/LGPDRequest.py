from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class LGPDRequest:
    id: UUID
    user_id: UUID
    type: str  # EXPORT | DELETION
    status: str  # PENDING | PROCESSING | COMPLETED | FAILED
    requested_at: datetime
    deadline_at: datetime
    completed_at: datetime | None = None
    export_url: str | None = None
    notes: str | None = None
