from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.AddCommentUseCase import AddCommentInput, AddCommentUseCase
from application.use_cases.AnswerQuestionUseCase import AnswerQuestionInput, AnswerQuestionUseCase
from application.use_cases.CreatePostUseCase import CreatePostInput, CreatePostUseCase
from application.use_cases.GetPostUseCase import GetPostUseCase
from application.use_cases.LikePostUseCase import LikePostUseCase
from application.use_cases.ReportContentUseCase import ReportContentInput, ReportContentUseCase
from application.use_cases.UnlikePostUseCase import UnlikePostUseCase
from domain.ports.ILGPDRepository import ILGPDRepository
from domain.services.FeedScoringService import FeedScoringService
from domain.services.LeadEligibilityService import LeadEligibilityService
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient, AuthenticatedUser
from infrastructure.external.FinanceClient import FinanceClient
from infrastructure.repositories.AnswerRepository import AnswerRepository
from infrastructure.repositories.CommentRepository import CommentRepository
from infrastructure.repositories.ContentReportRepository import ContentReportRepository
from infrastructure.repositories.LeadRepository import LeadRepository
from infrastructure.repositories.LGPDRepository import LGPDRepository
from infrastructure.repositories.LikeRepository import LikeRepository
from infrastructure.repositories.PostRepository import PostRepository
from infrastructure.repositories.ProfessionalProfileRepository import ProfessionalProfileRepository
from presentation.schemas.PostSchemas import (
    AddCommentRequest,
    AnswerRequest,
    AnswerResponse,
    CommentResponse,
    CreatePostRequest,
    PostResponse,
    ReportRequest,
)

router = APIRouter(prefix="/posts", tags=["posts"])

_auth_client = AuthClient()
_scoring = FeedScoringService()


async def _require_user(authorization: str = Header(...)) -> AuthenticatedUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    return await _auth_client.validate_token(authorization.removeprefix("Bearer "))


def _post_to_response(post) -> PostResponse:
    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        type=post.type,
        title=post.title,
        content=post.content,
        status=post.status,
        likes_count=post.likes_count,
        comments_count=post.comments_count,
        answers_count=post.answers_count,
        has_professional_answer=post.has_professional_answer,
        feed_score=post.feed_score,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    body: CreatePostRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> PostResponse:
    post_repo = PostRepository(session)
    use_case = CreatePostUseCase(post_repo, _scoring)
    try:
        post = await use_case.execute(
            CreatePostInput(
                user_id=UUID(current_user.user_id),
                type=body.type,
                title=body.title,
                content=body.content,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _post_to_response(post)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> PostResponse:
    post_repo = PostRepository(session)
    use_case = GetPostUseCase(post_repo)
    try:
        post = await use_case.execute(post_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _post_to_response(post)


@router.post("/{post_id}/likes", status_code=status.HTTP_204_NO_CONTENT)
async def like_post(
    post_id: UUID,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    post_repo = PostRepository(session)
    like_repo = LikeRepository(session)
    await LikePostUseCase(post_repo, like_repo, _scoring).execute(UUID(current_user.user_id), post_id)


@router.delete("/{post_id}/likes", status_code=status.HTTP_204_NO_CONTENT)
async def unlike_post(
    post_id: UUID,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    post_repo = PostRepository(session)
    like_repo = LikeRepository(session)
    await UnlikePostUseCase(post_repo, like_repo, _scoring).execute(UUID(current_user.user_id), post_id)


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    post_id: UUID,
    body: AddCommentRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> CommentResponse:
    post_repo = PostRepository(session)
    comment_repo = CommentRepository(session)
    use_case = AddCommentUseCase(post_repo, comment_repo, _scoring)
    try:
        comment = await use_case.execute(
            AddCommentInput(
                user_id=UUID(current_user.user_id),
                post_id=post_id,
                content=body.content,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return CommentResponse(
        id=comment.id,
        post_id=comment.post_id,
        user_id=comment.user_id,
        content=comment.content,
        created_at=comment.created_at,
    )


@router.post("/{post_id}/report", status_code=status.HTTP_204_NO_CONTENT)
async def report_post(
    post_id: UUID,
    body: ReportRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    report_repo = ContentReportRepository(session)
    await ReportContentUseCase(report_repo).execute(
        ReportContentInput(
            reporter_id=UUID(current_user.user_id),
            post_id=post_id,
            reason=body.reason,
            notes=body.notes,
        )
    )


@router.post("/{post_id}/answers", response_model=AnswerResponse, status_code=status.HTTP_201_CREATED)
async def answer_question(
    post_id: UUID,
    body: AnswerRequest,
    current_user: AuthenticatedUser = Depends(_require_user),
    session: AsyncSession = Depends(get_session),
) -> AnswerResponse:
    post_repo = PostRepository(session)
    prof_repo = ProfessionalProfileRepository(session)
    answer_repo = AnswerRepository(session)
    lead_repo = LeadRepository(session)
    lgpd_repo = LGPDRepository(session)
    lead_eligibility = LeadEligibilityService(lgpd_repo)
    finance_client = FinanceClient()
    use_case = AnswerQuestionUseCase(
        answer_repo, post_repo, prof_repo, lead_repo, lead_eligibility, _scoring
    )
    try:
        answer = await use_case.execute(
            AnswerQuestionInput(
                professional_user_id=UUID(current_user.user_id),
                post_id=post_id,
                content=body.content,
                question_author_id=UUID(body.question_author_id),
            )
        )
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return AnswerResponse(
        id=answer.id,
        post_id=answer.post_id,
        professional_id=answer.professional_id,
        user_id=answer.user_id,
        content=answer.content,
        created_at=answer.created_at,
    )
