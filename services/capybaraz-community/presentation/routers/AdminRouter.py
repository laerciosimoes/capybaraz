from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.VerifyProfessionalUseCase import VerifyProfessionalInput, VerifyProfessionalUseCase
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.repositories.ProfessionalProfileRepository import ProfessionalProfileRepository
from presentation.schemas.ProfessionalSchemas import ProfessionalProfileResponse, VerifyProfessionalRequest

router = APIRouter(prefix="/admin", tags=["admin"])

_auth_client = AuthClient()

ADMIN_EMAILS = set(e.strip() for e in __import__("os").getenv("ADMIN_EMAILS", "").split(",") if e.strip())


async def _require_admin(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    user = await _auth_client.validate_token(authorization.removeprefix("Bearer "))
    if ADMIN_EMAILS and user.email not in ADMIN_EMAILS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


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


@router.get("/professionals/pending", response_model=list[ProfessionalProfileResponse])
async def list_pending_professionals(
    limit: int = 50,
    offset: int = 0,
    current_user: AuthenticatedUser = Depends(_require_admin),
    session: AsyncSession = Depends(get_session),
) -> list[ProfessionalProfileResponse]:
    prof_repo = ProfessionalProfileRepository(session)
    profiles = await prof_repo.list_pending(limit=limit, offset=offset)
    return [_to_response(p) for p in profiles]


@router.post("/professionals/{profile_id}/verify", status_code=status.HTTP_204_NO_CONTENT)
async def verify_professional(
    profile_id: UUID,
    body: VerifyProfessionalRequest,
    current_user: AuthenticatedUser = Depends(_require_admin),
    session: AsyncSession = Depends(get_session),
) -> None:
    prof_repo = ProfessionalProfileRepository(session)
    use_case = VerifyProfessionalUseCase(prof_repo)
    try:
        await use_case.execute(
            VerifyProfessionalInput(
                profile_id=profile_id,
                approve=body.approve,
                rejection_reason=body.rejection_reason,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
