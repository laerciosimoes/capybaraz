from datetime import date
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.Announcement import Announcement
from domain.ports.IAnnouncementRepository import IAnnouncementRepository
from domain.value_objects.AnnouncementStatus import AnnouncementStatus
from domain.value_objects.AnnouncementType import AnnouncementType


class AnnouncementRepository(IAnnouncementRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, announcement: Announcement) -> Announcement:
        await self._session.execute(
            text("""
                INSERT INTO announcements
                    (id, professional_id, type, title, content, external_url,
                     status, cycle_start, click_count, expires_at, created_at, updated_at)
                VALUES
                    (:id, :professional_id, :type, :title, :content, :external_url,
                     :status, :cycle_start, :click_count, :expires_at, :created_at, :updated_at)
            """),
            {
                "id": str(announcement.id),
                "professional_id": str(announcement.professional_id),
                "type": announcement.type.value,
                "title": announcement.title,
                "content": announcement.content,
                "external_url": announcement.external_url,
                "status": announcement.status.value,
                "cycle_start": announcement.cycle_start,
                "click_count": announcement.click_count,
                "expires_at": announcement.expires_at,
                "created_at": announcement.created_at,
                "updated_at": announcement.updated_at,
            },
        )
        await self._session.commit()
        return announcement

    async def get_by_id(self, announcement_id: UUID) -> Announcement | None:
        result = await self._session.execute(
            text("SELECT * FROM announcements WHERE id = :id"),
            {"id": str(announcement_id)},
        )
        row = result.mappings().first()
        return self._to_entity(row) if row else None

    async def list_for_professional(self, professional_id: UUID) -> list[Announcement]:
        result = await self._session.execute(
            text("""
                SELECT * FROM announcements
                WHERE professional_id = :professional_id
                ORDER BY created_at DESC
            """),
            {"professional_id": str(professional_id)},
        )
        return [self._to_entity(r) for r in result.mappings().all()]

    async def count_cycle(self, professional_id: UUID, cycle_start: date) -> int:
        result = await self._session.execute(
            text("""
                SELECT COUNT(*) FROM announcements
                WHERE professional_id = :professional_id
                  AND cycle_start = :cycle_start
            """),
            {"professional_id": str(professional_id), "cycle_start": cycle_start},
        )
        return result.scalar() or 0

    async def increment_clicks(self, announcement_id: UUID) -> None:
        await self._session.execute(
            text("""
                UPDATE announcements
                SET click_count = click_count + 1, updated_at = now()
                WHERE id = :id
            """),
            {"id": str(announcement_id)},
        )
        await self._session.commit()

    async def list_active_sample(self, limit: int = 5) -> list[Announcement]:
        result = await self._session.execute(
            text("""
                SELECT * FROM announcements
                WHERE status = 'ACTIVE'
                  AND (expires_at IS NULL OR expires_at > now())
                ORDER BY RANDOM()
                LIMIT :limit
            """),
            {"limit": limit},
        )
        return [self._to_entity(r) for r in result.mappings().all()]

    @staticmethod
    def _to_entity(row) -> Announcement:  # type: ignore[type-arg]
        return Announcement(
            id=UUID(str(row["id"])),
            professional_id=UUID(str(row["professional_id"])),
            type=AnnouncementType(row["type"]),
            title=row["title"],
            content=row["content"],
            external_url=row.get("external_url"),
            status=AnnouncementStatus(row["status"]),
            cycle_start=row["cycle_start"],
            click_count=row["click_count"],
            expires_at=row.get("expires_at"),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
