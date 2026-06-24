from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateProfileRequest(BaseModel):
    display_name: str = Field(..., min_length=2, max_length=100)
    bio: str | None = Field(None, max_length=500)
    avatar_url: str | None = None
    health_interests: list[str] = Field(default_factory=list)


class UpdateProfileRequest(BaseModel):
    display_name: str | None = Field(None, min_length=2, max_length=100)
    bio: str | None = Field(None, max_length=500)
    avatar_url: str | None = None
    health_interests: list[str] | None = None
    is_public: bool | None = None


class ProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    display_name: str
    bio: str | None
    avatar_url: str | None
    health_interests: list[str]
    is_public: bool
    created_at: datetime
    updated_at: datetime
