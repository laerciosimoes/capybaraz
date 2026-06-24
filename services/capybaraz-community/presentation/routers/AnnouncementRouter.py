from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.CreateAnnouncementUseCase import CreateAnnouncementInput, CreateAnnouncementUseCase
from application.use_cases.GetAnnouncementsUseCase import GetAnnouncementsUseCase
from application.use_cases.RegisterAnnouncementClickUseCase import RegisterAnnouncementClickUseCase
from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.AnnouncementType import AnnouncementType
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.repositories.AnnouncementRepository import AnnouncementRepository
from infrastructure.repositories.LGPDRepository import LGPDRepository
from infrastructure.repositories.LeadRepository import LeadRepository
from infrastructure.repositories.ProfessionalProfileRepository import ProfessionalProfileRepository

router = APIRouter(prefix="/announcements", tags=["announcements"])

_auth_client = AuthClient()


async def _require_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    return await _auth_client.validate_token(authorization.removeprefix("Bearer "))


async def _optional_user(authorization: str | None = Header(default=None)) -> AuthenticatedUser | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        return await _auth_client.validate_token(authorization.removeprefix("Bearer "))
    except Exception:
        return None


class CreateAnnouncementRequest(BaseModel):
    type: AnnouncementType
    title: str
    content: str
    external_url: str | None = None
    expires_at: datetime | None = None


class AnnouncementResponse(BaseModel):
    id: UUID
    professional_id: UUID
    type: str
    title: str
    content: str
    external_url: str | None
    status: str
    cycle_start: str
    click_count: int
    expires_at: str | None
    created_at: str


class ClickResponse(BaseModel):
    external_url: str | None


@router.post("", response_model=AnnouncementResponse, status_code=status.HTTP_201_CREATED)
async def create_announcement(
    body: CreateAnnouncementRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> AnnouncementResponse:
    announcement_repo = AnnouncementRepository(session)
    prof_repo = ProfessionalProfileRepository(session)
    use_case = CreateAnnouncementUseCase(announcement_repo, prof_repo)
    try:
        result = await use_case.execute(
            CreateAnnouncementInput(
                professional_user_id=UUID(current_user.user_id),
                type=body.type,
                title=body.title,
                content=body.content,
                external_url=body.external_url,
                expires_at=body.expires_at,
            )
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return AnnouncementResponse(
        id=result.id,
        professional_id=result.professional_id,
        type=result.type.value,
        title=result.title,
        content=result.content,
        external_url=result.external_url,
        status=result.status.value,
        cycle_start=str(result.cycle_start),
        click_count=result.click_count,
        expires_at=result.expires_at.isoformat() if result.expires_at else None,
        created_at=result.created_at.isoformat(),
    )


@router.get("/mine", response_model=list[AnnouncementResponse])
async def get_my_announcements(
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> list[AnnouncementResponse]:
    announcement_repo = AnnouncementRepository(session)
    use_case = GetAnnouncementsUseCase(announcement_repo)
    results = await use_case.execute(UUID(current_user.user_id))
    return [
        AnnouncementResponse(
            id=a.id,
            professional_id=a.professional_id,
            type=a.type.value,
            title=a.title,
            content=a.content,
            external_url=a.external_url,
            status=a.status.value,
            cycle_start=str(a.cycle_start),
            click_count=a.click_count,
            expires_at=a.expires_at.isoformat() if a.expires_at else None,
            created_at=a.created_at.isoformat(),
        )
        for a in results
    ]


@router.post("/{announcement_id}/click", response_model=ClickResponse)
async def register_click(
    announcement_id: UUID,
    current_user: AuthenticatedUser | None = Depends(_optional_user),
    session: AsyncSession = Depends(get_session),
) -> ClickResponse:
    announcement_repo = AnnouncementRepository(session)
    lead_repo = LeadRepository(session)
    prof_repo = ProfessionalProfileRepository(session)
    lgpd_repo = LGPDRepository(session)
    lead_eligibility = LeadEligibilityService(lgpd_repo)
    use_case = RegisterAnnouncementClickUseCase(announcement_repo, lead_repo, prof_repo, lead_eligibility)
    try:
        external_url = await use_case.execute(
            announcement_id,
            UUID(current_user.user_id) if current_user else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ClickResponse(external_url=external_url)
