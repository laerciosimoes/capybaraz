from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass
class UserProfile:
    id: UUID
    user_id: UUID
    display_name: str
    bio: str | None = None
    avatar_url: str | None = None
    health_interests: list[str] = field(default_factory=list)
    is_public: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    deleted_at: datetime | None = None
