from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from domain.value_objects.PostType import PostType
from domain.value_objects.PostStatus import PostStatus


@dataclass
class Post:
    id: UUID
    user_id: UUID
    type: PostType
    content: str
    title: str | None = None
    status: PostStatus = PostStatus.PUBLISHED
    likes_count: int = 0
    comments_count: int = 0
    answers_count: int = 0
    has_professional_answer: bool = False
    feed_score: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
