from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from domain.value_objects.PostType import PostType
from domain.value_objects.PostStatus import PostStatus
from domain.value_objects.ReportReason import ReportReason


class CreatePostRequest(BaseModel):
    type: PostType
    content: str = Field(..., min_length=1, max_length=5000)
    title: str | None = Field(None, max_length=200)


class PostResponse(BaseModel):
    id: UUID
    user_id: UUID
    type: PostType
    title: str | None
    content: str
    status: PostStatus
    likes_count: int
    comments_count: int
    answers_count: int
    has_professional_answer: bool
    feed_score: float
    created_at: datetime
    updated_at: datetime


class CommentResponse(BaseModel):
    id: UUID
    post_id: UUID
    user_id: UUID
    content: str
    created_at: datetime


class AddCommentRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class ReportRequest(BaseModel):
    reason: ReportReason
    notes: str | None = Field(None, max_length=500)


class AnnouncementItem(BaseModel):
    id: UUID
    professional_id: UUID
    type: str
    title: str
    content: str
    external_url: str | None
    item_type: str = "announcement"


class FeedResponse(BaseModel):
    posts: list[PostResponse]
    announcements: list[AnnouncementItem] = []
    items: list[dict] = []
    next_cursor: str | None = None
    has_more: bool = False


class AnswerRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    question_author_id: str


class AnswerResponse(BaseModel):
    id: UUID
    post_id: UUID
    professional_id: UUID
    user_id: UUID
    content: str
    created_at: datetime
