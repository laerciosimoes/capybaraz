from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.CreateUserProfileUseCase import CreateUserProfileInput, CreateUserProfileUseCase
from application.use_cases.GetUserProfileUseCase import GetUserProfileUseCase
from application.use_cases.UpdateUserProfileUseCase import UpdateUserProfileInput, UpdateUserProfileUseCase
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.repositories.LGPDRepository import LGPDRepository
from infrastructure.repositories.UserProfileRepository import UserProfileRepository
from presentation.schemas.ProfileSchemas import CreateProfileRequest, ProfileResponse, UpdateProfileRequest
from infrastructure.database import get_session

router = APIRouter(prefix="/profile", tags=["profile"])

_auth_client = AuthClient()


async def _get_current_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    token = authorization.removeprefix("Bearer ")
    return await _auth_client.validate_token(token)


def _to_response(profile) -> ProfileResponse:
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        display_name=profile.display_name,
        bio=profile.bio,
        avatar_url=profile.avatar_url,
        health_interests=profile.health_interests,
        is_public=profile.is_public,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


@router.post("", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    body: CreateProfileRequest,
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ProfileResponse:
    profile_repo = UserProfileRepository(session)
    lgpd_repo = LGPDRepository(session)
    use_case = CreateUserProfileUseCase(profile_repo, lgpd_repo)
    try:
        profile = await use_case.execute(
            CreateUserProfileInput(
                user_id=UUID(current_user.user_id),
                display_name=body.display_name,
                bio=body.bio,
                avatar_url=body.avatar_url,
                health_interests=body.health_interests,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_response(profile)


@router.get("/me", response_model=ProfileResponse)
async def get_my_profile(
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ProfileResponse:
    profile_repo = UserProfileRepository(session)
    use_case = GetUserProfileUseCase(profile_repo)
    try:
        profile = await use_case.execute(UUID(current_user.user_id), requester_id=UUID(current_user.user_id))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_response(profile)


@router.put("/me", response_model=ProfileResponse)
async def update_my_profile(
    body: UpdateProfileRequest,
    current_user: AuthenticatedUser = Depends(_get_current_user),
    session: AsyncSession = Depends(get_session),
) -> ProfileResponse:
    profile_repo = UserProfileRepository(session)
    use_case = UpdateUserProfileUseCase(profile_repo)
    try:
        profile = await use_case.execute(
            UpdateUserProfileInput(
                user_id=UUID(current_user.user_id),
                display_name=body.display_name,
                bio=body.bio,
                avatar_url=body.avatar_url,
                health_interests=body.health_interests,
                is_public=body.is_public,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_response(profile)


@router.get("/{user_id}", response_model=ProfileResponse)
async def get_profile(
    user_id: UUID,
    authorization: str | None = Header(None),
    session: AsyncSession = Depends(get_session),
) -> ProfileResponse:
    requester_id: UUID | None = None
    if authorization and authorization.startswith("Bearer "):
        try:
            token = authorization.removeprefix("Bearer ")
            auth_user = await _auth_client.validate_token(token)
            requester_id = UUID(auth_user.user_id)
        except HTTPException:
            pass

    profile_repo = UserProfileRepository(session)
    use_case = GetUserProfileUseCase(profile_repo)
    try:
        profile = await use_case.execute(user_id, requester_id=requester_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return _to_response(profile)
