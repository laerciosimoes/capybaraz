import base64
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.Lead import Lead
from domain.ports.ILeadRepository import ILeadRepository
from domain.value_objects.LeadSource import LeadSource
from domain.value_objects.LeadStatus import LeadStatus


class LeadRepository(ILeadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, lead: Lead) -> Lead:
        await self._session.execute(
            text("""
                INSERT INTO leads (id, professional_id, user_id, post_id, announcement_id,
                    source, status, cycle_start, created_at, updated_at)
                VALUES (:id, :professional_id, :user_id, :post_id, :announcement_id,
                    :source, :status, :cycle_start, :created_at, :updated_at)
            """),
            {
                "id": str(lead.id),
                "professional_id": str(lead.professional_id),
                "user_id": str(lead.user_id) if lead.user_id else None,
                "post_id": str(lead.post_id) if lead.post_id else None,
                "announcement_id": str(lead.announcement_id) if lead.announcement_id else None,
                "source": lead.source.value,
                "status": lead.status.value,
                "cycle_start": lead.cycle_start,
                "created_at": lead.created_at,
                "updated_at": lead.updated_at,
            },
        )
        await self._session.commit()
        return lead

    async def count_cycle(self, professional_id: UUID, cycle_start: date) -> int:
        result = await self._session.execute(
            text("""
                SELECT COUNT(*) FROM leads
                WHERE professional_id = :professional_id
                  AND cycle_start = :cycle_start
                  AND status != 'ANONYMOUS'
            """),
            {"professional_id": str(professional_id), "cycle_start": cycle_start},
        )
        return result.scalar() or 0

    async def list_for_professional(
        self,
        professional_id: UUID,
        status: LeadStatus | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> tuple[list[Lead], str | None]:
        where = "professional_id = :professional_id"
        params: dict = {"professional_id": str(professional_id), "limit": limit + 1}
        if status:
            where += " AND status = :status"
            params["status"] = status.value
        if cursor:
            decoded = base64.b64decode(cursor.encode()).decode()
            where += " AND id::text < :cursor_id"
            params["cursor_id"] = decoded

        result = await self._session.execute(
            text(f"SELECT * FROM leads WHERE {where} ORDER BY created_at DESC, id DESC LIMIT :limit"),
            params,
        )
        rows = result.mappings().all()
        leads = [self._to_entity(r) for r in rows[:limit]]
        next_cursor: str | None = None
        if len(rows) > limit:
            next_cursor = base64.b64encode(str(leads[-1].id).encode()).decode()
        return leads, next_cursor

    async def update_status(self, lead_id: UUID, professional_id: UUID, status: LeadStatus) -> None:
        await self._session.execute(
            text("""
                UPDATE leads SET status = :status, updated_at = now()
                WHERE id = :id AND professional_id = :professional_id
            """),
            {"id": str(lead_id), "professional_id": str(professional_id), "status": status.value},
        )
        await self._session.commit()

    async def anonymise_by_user(self, user_id: UUID) -> None:
        await self._session.execute(
            text("""
                UPDATE leads SET status = 'ANONYMOUS', user_id = NULL, updated_at = now()
                WHERE user_id = :user_id
            """),
            {"user_id": str(user_id)},
        )
        await self._session.commit()

    @staticmethod
    def _to_entity(row: dict) -> Lead:  # type: ignore[type-arg]
        return Lead(
            id=UUID(str(row["id"])),
            professional_id=UUID(str(row["professional_id"])),
            user_id=UUID(str(row["user_id"])) if row.get("user_id") else None,
            post_id=UUID(str(row["post_id"])) if row.get("post_id") else None,
            announcement_id=UUID(str(row["announcement_id"])) if row.get("announcement_id") else None,
            source=LeadSource(row["source"]),
            status=LeadStatus(row["status"]),
            cycle_start=row["cycle_start"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
