from dataclasses import dataclass
from uuid import UUID, uuid4
from datetime import datetime

from domain.entities.UserProfile import UserProfile
from domain.ports.IUserProfileRepository import IUserProfileRepository
from domain.ports.ILGPDRepository import ILGPDRepository
from domain.value_objects.ConsentPurpose import ConsentPurpose


@dataclass
class CreateUserProfileInput:
    user_id: UUID
    display_name: str
    bio: str | None = None
    avatar_url: str | None = None
    health_interests: list[str] | None = None


class CreateUserProfileUseCase:
    def __init__(
        self,
        profile_repo: IUserProfileRepository,
        lgpd_repo: ILGPDRepository,
    ) -> None:
        self._profile_repo = profile_repo
        self._lgpd_repo = lgpd_repo

    async def execute(self, input: CreateUserProfileInput) -> UserProfile:
        consents = await self._lgpd_repo.get_current_consents(input.user_id)
        if not consents.get(ConsentPurpose.PLATFORM_USAGE, False):
            raise ValueError("LGPD platform_usage consent required before creating profile")

        existing = await self._profile_repo.get_by_user_id(input.user_id)
        if existing:
            raise ValueError("Profile already exists for this user")

        profile = UserProfile(
            id=uuid4(),
            user_id=input.user_id,
            display_name=input.display_name,
            bio=input.bio,
            avatar_url=input.avatar_url,
            health_interests=input.health_interests or [],
        )
        return await self._profile_repo.create(profile)
