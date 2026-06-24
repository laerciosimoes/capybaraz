from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.repositories.ContentReportRepository import ContentReportRepository

router = APIRouter(prefix="/admin/reports", tags=["admin-reports"])

_auth_client = AuthClient()

_ADMIN_EMAILS = set(e.strip() for e in __import__("os").getenv("ADMIN_EMAILS", "").split(",") if e.strip())


async def _require_admin(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    user = await _auth_client.validate_token(authorization.removeprefix("Bearer "))
    if _ADMIN_EMAILS and user.email not in _ADMIN_EMAILS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


class ResolveReportRequest(BaseModel):
    action: str


@router.get("")
async def list_reports(
    limit: int = 50,
    offset: int = 0,
    current_user: AuthenticatedUser = Depends(_require_admin),
    session: AsyncSession = Depends(get_session),
) -> list[dict]:  # type: ignore[type-arg]
    report_repo = ContentReportRepository(session)
    return await report_repo.list_pending(limit=limit, offset=offset)


@router.post("/{report_id}/resolve", status_code=status.HTTP_204_NO_CONTENT)
async def resolve_report(
    report_id: UUID,
    body: ResolveReportRequest,
    current_user: AuthenticatedUser = Depends(_require_admin),
    session: AsyncSession = Depends(get_session),
) -> None:
    allowed_actions = {"DISMISSED", "REMOVED"}
    if body.action not in allowed_actions:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"action must be one of {allowed_actions}",
        )
    report_repo = ContentReportRepository(session)
    await report_repo.resolve(report_id, body.action)
