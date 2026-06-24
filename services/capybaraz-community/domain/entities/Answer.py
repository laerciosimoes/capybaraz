from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass
class Answer:
    id: UUID
    post_id: UUID
    professional_id: UUID
    user_id: UUID
    content: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
