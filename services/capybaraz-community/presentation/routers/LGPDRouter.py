from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.GetConsentsUseCase import GetConsentsUseCase
from application.use_cases.RecordConsentUseCase import RecordConsentInput, RecordConsentUseCase
from application.use_cases.RequestDataDeletionUseCase import RequestDataDeletionUseCase
from application.use_cases.RequestDataExportUseCase import RequestDataExportUseCase
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.repositories.LGPDRepository import LGPDRepository
from presentation.schemas.LGPDSchemas import (
    ConsentRequest,
    ConsentResponse,
    ConsentsResponse,
    LGPDRequestResponse,
)

router = APIRouter(prefix="/lgpd", tags=["lgpd"])

_auth_client = AuthClient()


async def _get_current_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    token = authorization.removeprefix("Bearer ")
    return await _auth_client.validate_token(token)


@router.post("/consent", response_model=ConsentsResponse, status_code=status.HTTP_200_OK)
async def record_consent(
    body: ConsentRequest,
    request: Request,
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ConsentsResponse:
    lgpd_repo = LGPDRepository(session)
    use_case = RecordConsentUseCase(lgpd_repo)
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent")
    result = await use_case.execute(
        RecordConsentInput(
            user_id=UUID(current_user.user_id),
            consents={body.purpose: body.granted},
            ip_address=ip_address,
            user_agent=user_agent,
        )
    )
    return ConsentsResponse(
        consents=[ConsentResponse(purpose=p, granted=g) for p, g in result.items()]
    )


@router.get("/consents", response_model=ConsentsResponse)
async def get_consents(
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ConsentsResponse:
    lgpd_repo = LGPDRepository(session)
    use_case = GetConsentsUseCase(lgpd_repo)
    result = await use_case.execute(UUID(current_user.user_id))
    return ConsentsResponse(
        consents=[ConsentResponse(purpose=p, granted=g) for p, g in result.items()]
    )


@router.post("/request/export", response_model=LGPDRequestResponse, status_code=status.HTTP_201_CREATED)
async def request_data_export(
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> LGPDRequestResponse:
    lgpd_repo = LGPDRepository(session)
    use_case = RequestDataExportUseCase(lgpd_repo)
    try:
        result = await use_case.execute(UUID(current_user.user_id))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return LGPDRequestResponse(request_id=result.request_id, deadline_at=result.deadline_at)


@router.post("/request/deletion", response_model=LGPDRequestResponse, status_code=status.HTTP_201_CREATED)
async def request_data_deletion(
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> LGPDRequestResponse:
    lgpd_repo = LGPDRepository(session)
    use_case = RequestDataDeletionUseCase(lgpd_repo)
    try:
        result = await use_case.execute(UUID(current_user.user_id))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return LGPDRequestResponse(request_id=result.request_id, deadline_at=result.deadline_at)
