from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID

from domain.value_objects.AnnouncementStatus import AnnouncementStatus
from domain.value_objects.AnnouncementType import AnnouncementType


@dataclass
class Announcement:
    id: UUID
    professional_id: UUID
    type: AnnouncementType
    title: str
    content: str
    status: AnnouncementStatus = AnnouncementStatus.ACTIVE
    external_url: str | None = None
    cycle_start: date = field(default_factory=lambda: date.today().replace(day=1))
    click_count: int = 0
    expires_at: datetime | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
