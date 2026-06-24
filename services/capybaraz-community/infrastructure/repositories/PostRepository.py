import base64
from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.Post import Post
from domain.ports.IPostRepository import IPostRepository
from domain.value_objects.PostStatus import PostStatus
from domain.value_objects.PostType import PostType


class PostRepository(IPostRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, post: Post) -> Post:
        await self._session.execute(
            text("""
                INSERT INTO posts (id, user_id, type, title, content, status,
                    likes_count, comments_count, answers_count,
                    has_professional_answer, feed_score, created_at, updated_at)
                VALUES (:id, :user_id, :type, :title, :content, :status,
                    :likes_count, :comments_count, :answers_count,
                    :has_professional_answer, :feed_score, :created_at, :updated_at)
            """),
            {
                "id": str(post.id),
                "user_id": str(post.user_id),
                "type": post.type.value,
                "title": post.title,
                "content": post.content,
                "status": post.status.value,
                "likes_count": post.likes_count,
                "comments_count": post.comments_count,
                "answers_count": post.answers_count,
                "has_professional_answer": post.has_professional_answer,
                "feed_score": post.feed_score,
                "created_at": post.created_at,
                "updated_at": post.updated_at,
            },
        )
        await self._session.commit()
        return post

    async def get_by_id(self, post_id: UUID) -> Post | None:
        result = await self._session.execute(
            text("SELECT * FROM posts WHERE id = :id"),
            {"id": str(post_id)},
        )
        row = result.mappings().first()
        return self._to_entity(row) if row else None

    async def get_feed_preview(self, limit: int = 10) -> list[Post]:
        result = await self._session.execute(
            text("""
                SELECT * FROM posts
                WHERE status = 'PUBLISHED'
                ORDER BY created_at DESC
                LIMIT :limit
            """),
            {"limit": limit},
        )
        return [self._to_entity(r) for r in result.mappings().all()]

    async def get_feed_page(self, cursor: str | None, limit: int) -> tuple[list[Post], str | None]:
        if cursor:
            decoded = base64.b64decode(cursor.encode()).decode()
            cursor_score, cursor_id = decoded.split("|")
            result = await self._session.execute(
                text("""
                    SELECT * FROM posts
                    WHERE status = 'PUBLISHED'
                      AND (feed_score, id::text) < (:score, :id)
                    ORDER BY feed_score DESC, id DESC
                    LIMIT :limit
                """),
                {"score": float(cursor_score), "id": cursor_id, "limit": limit + 1},
            )
        else:
            result = await self._session.execute(
                text("""
                    SELECT * FROM posts
                    WHERE status = 'PUBLISHED'
                    ORDER BY feed_score DESC, id DESC
                    LIMIT :limit
                """),
                {"limit": limit + 1},
            )

        rows = result.mappings().all()
        posts = [self._to_entity(r) for r in rows[:limit]]
        next_cursor: str | None = None
        if len(rows) > limit:
            last = posts[-1]
            raw = f"{last.feed_score}|{last.id}"
            next_cursor = base64.b64encode(raw.encode()).decode()
        return posts, next_cursor

    async def update_counts(
        self,
        post_id: UUID,
        *,
        likes_delta: int = 0,
        comments_delta: int = 0,
        answers_delta: int = 0,
        has_professional_answer: bool | None = None,
    ) -> None:
        sets = []
        params: dict = {"id": str(post_id)}
        if likes_delta:
            sets.append("likes_count = likes_count + :likes_delta")
            params["likes_delta"] = likes_delta
        if comments_delta:
            sets.append("comments_count = comments_count + :comments_delta")
            params["comments_delta"] = comments_delta
        if answers_delta:
            sets.append("answers_count = answers_count + :answers_delta")
            params["answers_delta"] = answers_delta
        if has_professional_answer is not None:
            sets.append("has_professional_answer = :has_professional_answer")
            params["has_professional_answer"] = has_professional_answer
        if not sets:
            return
        sets.append("updated_at = now()")
        await self._session.execute(
            text(f"UPDATE posts SET {', '.join(sets)} WHERE id = :id"),
            params,
        )
        await self._session.commit()

    async def update_feed_score(self, post_id: UUID, score: float) -> None:
        await self._session.execute(
            text("UPDATE posts SET feed_score = :score, updated_at = now() WHERE id = :id"),
            {"id": str(post_id), "score": score},
        )
        await self._session.commit()

    async def update_status(self, post_id: UUID, status: PostStatus) -> None:
        await self._session.execute(
            text("UPDATE posts SET status = :status, updated_at = now() WHERE id = :id"),
            {"id": str(post_id), "status": status.value},
        )
        await self._session.commit()

    @staticmethod
    def _to_entity(row: dict) -> Post:  # type: ignore[type-arg]
        return Post(
            id=UUID(str(row["id"])),
            user_id=UUID(str(row["user_id"])),
            type=PostType(row["type"]),
            title=row.get("title"),
            content=row["content"],
            status=PostStatus(row["status"]),
            likes_count=row["likes_count"],
            comments_count=row["comments_count"],
            answers_count=row["answers_count"],
            has_professional_answer=row["has_professional_answer"],
            feed_score=float(row["feed_score"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
