from uuid import UUID, uuid4
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.ports.IContentReportRepository import IContentReportRepository
from domain.value_objects.ReportReason import ReportReason


class ContentReportRepository(IContentReportRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        reporter_id: UUID,
        post_id: UUID,
        reason: ReportReason,
        notes: str | None = None,
    ) -> None:
        await self._session.execute(
            text("""
                INSERT INTO content_reports (id, reporter_id, post_id, reason, notes, status, created_at)
                VALUES (:id, :reporter_id, :post_id, :reason, :notes, 'PENDING', :created_at)
            """),
            {
                "id": str(uuid4()),
                "reporter_id": str(reporter_id),
                "post_id": str(post_id),
                "reason": reason.value,
                "notes": notes,
                "created_at": datetime.utcnow(),
            },
        )
        await self._session.commit()

    async def list_pending(self, limit: int = 50, offset: int = 0) -> list[dict]:  # type: ignore[type-arg]
        result = await self._session.execute(
            text("""
                SELECT cr.*, p.content as post_content, p.type as post_type
                FROM content_reports cr
                JOIN posts p ON p.id = cr.post_id
                WHERE cr.status = 'PENDING'
                ORDER BY cr.created_at ASC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset},
        )
        return [dict(r) for r in result.mappings().all()]

    async def resolve(self, report_id: UUID, action: str) -> None:
        await self._session.execute(
            text("""
                UPDATE content_reports
                SET status = :action, resolved_at = now()
                WHERE id = :id
            """),
            {"id": str(report_id), "action": action},
        )
        await self._session.commit()
