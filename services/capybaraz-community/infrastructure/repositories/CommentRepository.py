from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.Comment import Comment
from domain.ports.ICommentRepository import ICommentRepository


class CommentRepository(ICommentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, comment: Comment) -> Comment:
        await self._session.execute(
            text("""
                INSERT INTO comments (id, post_id, user_id, content, created_at)
                VALUES (:id, :post_id, :user_id, :content, :created_at)
            """),
            {
                "id": str(comment.id),
                "post_id": str(comment.post_id),
                "user_id": str(comment.user_id),
                "content": comment.content,
                "created_at": comment.created_at,
            },
        )
        await self._session.commit()
        return comment

    async def get_by_post_id(self, post_id: UUID, limit: int = 50) -> list[Comment]:
        result = await self._session.execute(
            text("""
                SELECT * FROM comments
                WHERE post_id = :post_id
                ORDER BY created_at ASC
                LIMIT :limit
            """),
            {"post_id": str(post_id), "limit": limit},
        )
        return [
            Comment(
                id=UUID(str(r["id"])),
                post_id=UUID(str(r["post_id"])),
                user_id=UUID(str(r["user_id"])),
                content=r["content"],
                created_at=r["created_at"],
            )
            for r in result.mappings().all()
        ]
