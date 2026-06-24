from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID

from domain.value_objects.LeadSource import LeadSource
from domain.value_objects.LeadStatus import LeadStatus


@dataclass
class Lead:
    id: UUID
    professional_id: UUID
    source: LeadSource
    status: LeadStatus = LeadStatus.NEW
    user_id: UUID | None = None
    post_id: UUID | None = None
    announcement_id: UUID | None = None
    cycle_start: date = field(default_factory=date.today)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
