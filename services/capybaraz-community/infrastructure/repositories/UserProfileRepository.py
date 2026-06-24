from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.UserProfile import UserProfile
from domain.ports.IUserProfileRepository import IUserProfileRepository


class UserProfileRepository(IUserProfileRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, profile: UserProfile) -> UserProfile:
        await self._session.execute(
            text("""
                INSERT INTO user_profiles
                  (id, user_id, display_name, bio, avatar_url, health_interests, is_public, created_at, updated_at)
                VALUES
                  (:id, :user_id, :display_name, :bio, :avatar_url, :health_interests, :is_public, :created_at, :updated_at)
            """),
            {
                "id": str(profile.id),
                "user_id": str(profile.user_id),
                "display_name": profile.display_name,
                "bio": profile.bio,
                "avatar_url": profile.avatar_url,
                "health_interests": profile.health_interests,
                "is_public": profile.is_public,
                "created_at": profile.created_at,
                "updated_at": profile.updated_at,
            },
        )
        await self._session.commit()
        return profile

    async def get_by_user_id(self, user_id: UUID) -> UserProfile | None:
        result = await self._session.execute(
            text("SELECT * FROM user_profiles WHERE user_id = :user_id AND deleted_at IS NULL"),
            {"user_id": str(user_id)},
        )
        row = result.mappings().first()
        if not row:
            return None
        return self._to_entity(row)

    async def update(self, profile: UserProfile) -> UserProfile:
        await self._session.execute(
            text("""
                UPDATE user_profiles
                SET display_name = :display_name,
                    bio = :bio,
                    avatar_url = :avatar_url,
                    health_interests = :health_interests,
                    is_public = :is_public,
                    updated_at = :updated_at
                WHERE user_id = :user_id
            """),
            {
                "user_id": str(profile.user_id),
                "display_name": profile.display_name,
                "bio": profile.bio,
                "avatar_url": profile.avatar_url,
                "health_interests": profile.health_interests,
                "is_public": profile.is_public,
                "updated_at": datetime.utcnow(),
            },
        )
        await self._session.commit()
        return profile

    async def soft_delete(self, user_id: UUID) -> None:
        await self._session.execute(
            text("UPDATE user_profiles SET deleted_at = now() WHERE user_id = :user_id"),
            {"user_id": str(user_id)},
        )
        await self._session.commit()

    @staticmethod
    def _to_entity(row: dict) -> UserProfile:  # type: ignore[type-arg]
        return UserProfile(
            id=UUID(str(row["id"])),
            user_id=UUID(str(row["user_id"])),
            display_name=row["display_name"],
            bio=row.get("bio"),
            avatar_url=row.get("avatar_url"),
            health_interests=list(row.get("health_interests") or []),
            is_public=row["is_public"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            deleted_at=row.get("deleted_at"),
        )
