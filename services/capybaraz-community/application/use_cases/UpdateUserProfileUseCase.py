from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from domain.entities.UserProfile import UserProfile
from domain.ports.IUserProfileRepository import IUserProfileRepository


@dataclass
class UpdateUserProfileInput:
    user_id: UUID
    display_name: str | None = None
    bio: str | None = None
    avatar_url: str | None = None
    health_interests: list[str] | None = None
    is_public: bool | None = None


class UpdateUserProfileUseCase:
    def __init__(self, profile_repo: IUserProfileRepository) -> None:
        self._profile_repo = profile_repo

    async def execute(self, input: UpdateUserProfileInput) -> UserProfile:
        profile = await self._profile_repo.get_by_user_id(input.user_id)
        if not profile:
            raise ValueError("Profile not found")

        if input.display_name is not None:
            profile.display_name = input.display_name
        if input.bio is not None:
            profile.bio = input.bio
        if input.avatar_url is not None:
            profile.avatar_url = input.avatar_url
        if input.health_interests is not None:
            profile.health_interests = input.health_interests
        if input.is_public is not None:
            profile.is_public = input.is_public

        profile.updated_at = datetime.utcnow()
        return await self._profile_repo.update(profile)
