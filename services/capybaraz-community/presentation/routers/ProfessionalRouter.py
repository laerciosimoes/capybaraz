from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.RegisterAsProfessionalUseCase import (
    RegisterAsProfessionalInput,
    RegisterAsProfessionalUseCase,
)
from application.use_cases.SyncSubscriptionTierUseCase import SyncSubscriptionTierUseCase
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.external.FinanceClient import FinanceClient
from infrastructure.repositories.ProfessionalProfileRepository import ProfessionalProfileRepository
from presentation.schemas.ProfessionalSchemas import (
    ProfessionalProfileResponse,
    RegisterProfessionalRequest,
)

router = APIRouter(prefix="/professionals", tags=["professionals"])

_auth_client = AuthClient()
_finance_client = FinanceClient()


async def _require_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    return await _auth_client.validate_token(authorization.removeprefix("Bearer "))


def _to_response(p) -> ProfessionalProfileResponse:
    return ProfessionalProfileResponse(
        id=p.id,
        user_id=p.user_id,
        specialties=p.specialties,
        credential_number=p.credential_number,
        credential_body=p.credential_body,
        credential_state=p.credential_state,
        verification_status=p.verification_status,
        subscription_tier=p.subscription_tier,
        website=p.website,
        linkedin=p.linkedin,
        verified_at=p.verified_at,
        created_at=p.created_at,
    )


@router.post("/register", response_model=ProfessionalProfileResponse, status_code=status.HTTP_201_CREATED)
async def register_as_professional(
    body: RegisterProfessionalRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> ProfessionalProfileResponse:
    prof_repo = ProfessionalProfileRepository(session)
    use_case = RegisterAsProfessionalUseCase(prof_repo)
    try:
        profile = await use_case.execute(
            RegisterAsProfessionalInput(
                user_id=UUID(current_user.user_id),
                specialties=body.specialties,
                credential_number=body.credential_number,
                credential_body=body.credential_body,
                credential_state=body.credential_state,
                website=body.website,
                linkedin=body.linkedin,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return _to_response(profile)


@router.get("/{user_id}", response_model=ProfessionalProfileResponse)
async def get_professional_profile(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> ProfessionalProfileResponse:
    prof_repo = ProfessionalProfileRepository(session)
    profile = await prof_repo.get_by_user_id(user_id)
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Professional profile not found")
    return _to_response(profile)
