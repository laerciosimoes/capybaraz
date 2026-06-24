from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.ports.ILikeRepository import ILikeRepository


class LikeRepository(ILikeRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def like(self, user_id: UUID, post_id: UUID) -> bool:
        result = await self._session.execute(
            text("""
                INSERT INTO likes (user_id, post_id)
                VALUES (:user_id, :post_id)
                ON CONFLICT (user_id, post_id) DO NOTHING
            """),
            {"user_id": str(user_id), "post_id": str(post_id)},
        )
        await self._session.commit()
        return result.rowcount > 0

    async def unlike(self, user_id: UUID, post_id: UUID) -> bool:
        result = await self._session.execute(
            text("DELETE FROM likes WHERE user_id = :user_id AND post_id = :post_id"),
            {"user_id": str(user_id), "post_id": str(post_id)},
        )
        await self._session.commit()
        return result.rowcount > 0

    async def has_liked(self, user_id: UUID, post_id: UUID) -> bool:
        result = await self._session.execute(
            text("SELECT 1 FROM likes WHERE user_id = :user_id AND post_id = :post_id"),
            {"user_id": str(user_id), "post_id": str(post_id)},
        )
        return result.first() is not None
