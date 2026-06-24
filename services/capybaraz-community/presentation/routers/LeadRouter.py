from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.GetLeadDashboardUseCase import GetLeadDashboardUseCase
from application.use_cases.UpdateLeadStatusUseCase import UpdateLeadStatusUseCase
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.external.FinanceClient import FinanceClient
from infrastructure.repositories.LeadRepository import LeadRepository
from domain.value_objects.LeadStatus import LeadStatus

router = APIRouter(prefix="/leads", tags=["leads"])

_auth_client = AuthClient()
_finance_client = FinanceClient()


async def _require_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    return await _auth_client.validate_token(authorization.removeprefix("Bearer "))


class LeadResponse(BaseModel):
    id: UUID
    professional_id: UUID
    user_id: UUID | None
    post_id: UUID | None
    announcement_id: UUID | None
    source: str
    status: str
    cycle_start: str
    created_at: str


class LeadDashboardResponse(BaseModel):
    leads: list[LeadResponse]
    next_cursor: str | None
    has_more: bool
    used_this_cycle: int
    cycle_limit: int | None


class UpdateLeadStatusRequest(BaseModel):
    status: LeadStatus


@router.get("", response_model=LeadDashboardResponse)
async def get_lead_dashboard(
    status_filter: str | None = None,
    cursor: str | None = None,
    limit: int = 20,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> LeadDashboardResponse:
    lead_repo = LeadRepository(session)
    use_case = GetLeadDashboardUseCase(lead_repo, _finance_client)
    lead_status = LeadStatus(status_filter) if status_filter else None
    result = await use_case.execute(
        UUID(current_user.user_id),
        status=lead_status,
        cursor=cursor,
        limit=min(limit, 50),
    )
    return LeadDashboardResponse(
        leads=[
            LeadResponse(
                id=l.id,
                professional_id=l.professional_id,
                user_id=l.user_id,
                post_id=l.post_id,
                announcement_id=l.announcement_id,
                source=l.source.value,
                status=l.status.value,
                cycle_start=str(l.cycle_start),
                created_at=l.created_at.isoformat(),
            )
            for l in result.leads
        ],
        next_cursor=result.next_cursor,
        has_more=result.has_more,
        used_this_cycle=result.used_this_cycle,
        cycle_limit=result.cycle_limit,
    )


@router.patch("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_lead_status(
    lead_id: UUID,
    body: UpdateLeadStatusRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    lead_repo = LeadRepository(session)
    use_case = UpdateLeadStatusUseCase(lead_repo)
    try:
        await use_case.execute(lead_id, UUID(current_user.user_id), body.status)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
