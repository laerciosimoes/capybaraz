from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.Answer import Answer
from domain.ports.IAnswerRepository import IAnswerRepository


class AnswerRepository(IAnswerRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, answer: Answer) -> Answer:
        await self._session.execute(
            text("""
                INSERT INTO answers (id, post_id, professional_id, user_id, content, created_at, updated_at)
                VALUES (:id, :post_id, :professional_id, :user_id, :content, :created_at, :updated_at)
            """),
            {
                "id": str(answer.id),
                "post_id": str(answer.post_id),
                "professional_id": str(answer.professional_id),
                "user_id": str(answer.user_id),
                "content": answer.content,
                "created_at": answer.created_at,
                "updated_at": answer.updated_at,
            },
        )
        await self._session.commit()
        return answer

    async def get_by_post_id(self, post_id: UUID) -> list[Answer]:
        result = await self._session.execute(
            text("SELECT * FROM answers WHERE post_id = :post_id ORDER BY created_at ASC"),
            {"post_id": str(post_id)},
        )
        return [
            Answer(
                id=UUID(str(r["id"])),
                post_id=UUID(str(r["post_id"])),
                professional_id=UUID(str(r["professional_id"])),
                user_id=UUID(str(r["user_id"])),
                content=r["content"],
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in result.mappings().all()
        ]

    async def has_answered(self, post_id: UUID, professional_id: UUID) -> bool:
        result = await self._session.execute(
            text("SELECT 1 FROM answers WHERE post_id = :post_id AND professional_id = :professional_id"),
            {"post_id": str(post_id), "professional_id": str(professional_id)},
        )
        return result.first() is not None
