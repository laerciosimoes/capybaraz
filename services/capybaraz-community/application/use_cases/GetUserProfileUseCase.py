from uuid import UUID

from domain.entities.UserProfile import UserProfile
from domain.ports.IUserProfileRepository import IUserProfileRepository


class GetUserProfileUseCase:
    def __init__(self, profile_repo: IUserProfileRepository) -> None:
        self._profile_repo = profile_repo

    async def execute(self, user_id: UUID, requester_id: UUID | None = None) -> UserProfile:
        profile = await self._profile_repo.get_by_user_id(user_id)
        if not profile or profile.deleted_at is not None:
            raise ValueError("Profile not found")
        if not profile.is_public and requester_id != user_id:
            raise PermissionError("Profile is private")
        return profile
