from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.LGPDConsent import LGPDConsent
from domain.entities.LGPDRequest import LGPDRequest
from domain.ports.ILGPDRepository import ILGPDRepository
from domain.value_objects.ConsentPurpose import ConsentPurpose


class LGPDRepository(ILGPDRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record_consent(self, consent: LGPDConsent) -> LGPDConsent:
        await self._session.execute(
            text("""
                INSERT INTO lgpd_consents (id, user_id, purpose, granted, ip_address, user_agent, created_at)
                VALUES (:id, :user_id, :purpose, :granted, :ip_address, :user_agent, :created_at)
            """),
            {
                "id": str(consent.id),
                "user_id": str(consent.user_id),
                "purpose": consent.purpose.value,
                "granted": consent.granted,
                "ip_address": consent.ip_address,
                "user_agent": consent.user_agent,
                "created_at": consent.created_at,
            },
        )
        await self._session.commit()
        return consent

    async def get_current_consents(self, user_id: UUID) -> dict[ConsentPurpose, bool]:
        # Most recent row per (user_id, purpose) determines current state
        result = await self._session.execute(
            text("""
                SELECT DISTINCT ON (purpose) purpose, granted
                FROM lgpd_consents
                WHERE user_id = :user_id
                ORDER BY purpose, created_at DESC
            """),
            {"user_id": str(user_id)},
        )
        rows = result.mappings().all()
        return {ConsentPurpose(r["purpose"]): r["granted"] for r in rows}

    async def create_request(self, request: LGPDRequest) -> LGPDRequest:
        await self._session.execute(
            text("""
                INSERT INTO lgpd_requests (id, user_id, type, status, requested_at, deadline_at)
                VALUES (:id, :user_id, :type, :status, :requested_at, :deadline_at)
            """),
            {
                "id": str(request.id),
                "user_id": str(request.user_id),
                "type": request.type,
                "status": request.status,
                "requested_at": request.requested_at,
                "deadline_at": request.deadline_at,
            },
        )
        await self._session.commit()
        return request

    async def get_pending_request(self, user_id: UUID, request_type: str) -> LGPDRequest | None:
        result = await self._session.execute(
            text("""
                SELECT * FROM lgpd_requests
                WHERE user_id = :user_id AND type = :type AND status = 'PENDING'
                ORDER BY requested_at DESC LIMIT 1
            """),
            {"user_id": str(user_id), "type": request_type},
        )
        row = result.mappings().first()
        if not row:
            return None
        return LGPDRequest(
            id=UUID(str(row["id"])),
            user_id=UUID(str(row["user_id"])),
            type=row["type"],
            status=row["status"],
            requested_at=row["requested_at"],
            deadline_at=row["deadline_at"],
            completed_at=row.get("completed_at"),
            export_url=row.get("export_url"),
            notes=row.get("notes"),
        )
