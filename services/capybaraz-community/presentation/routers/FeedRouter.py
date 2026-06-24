from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from application.use_cases.GetFeedPreviewUseCase import GetFeedPreviewUseCase
from application.use_cases.GetFeedUseCase import GetFeedUseCase
from domain.entities.Announcement import Announcement
from domain.entities.Post import Post
from domain.services.FeedScoringService import FeedScoringService
from infrastructure.cache import cache_get, cache_set
from infrastructure.database import get_session
from infrastructure.external.AuthClient import AuthClient
from infrastructure.repositories.AnnouncementRepository import AnnouncementRepository
from infrastructure.repositories.PostRepository import PostRepository
from presentation.schemas.PostSchemas import AnnouncementItem, FeedResponse, PostResponse

_PREVIEW_CACHE_KEY = "feed:preview"
_PREVIEW_TTL = 60

router = APIRouter(prefix="/feed", tags=["feed"])

_auth_client = AuthClient()
_scoring = FeedScoringService()


def _post_to_response(post: Post) -> PostResponse:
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


def _announcement_to_item(a: Announcement) -> AnnouncementItem:
    return AnnouncementItem(
        id=a.id,
        professional_id=a.professional_id,
        type=a.type.value,
        title=a.title,
        content=a.content,
        external_url=a.external_url,
    )


@router.get("/preview", response_model=FeedResponse)
async def feed_preview(
    session: AsyncSession = Depends(get_session),
) -> FeedResponse:
    cached = await cache_get(_PREVIEW_CACHE_KEY)
    if cached:
        return FeedResponse(**cached)

    post_repo = PostRepository(session)
    use_case = GetFeedPreviewUseCase(post_repo)
    posts = await use_case.execute()
    response = FeedResponse(posts=[_post_to_response(p) for p in posts])
    await cache_set(_PREVIEW_CACHE_KEY, response.model_dump(), ttl=_PREVIEW_TTL)
    return response


@router.get("", response_model=FeedResponse)
async def feed(
    cursor: str | None = None,
    limit: int = 20,
    authorization: str = Header(...),
    session: AsyncSession = Depends(get_session),
) -> FeedResponse:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    token = authorization.removeprefix("Bearer ")
    await _auth_client.validate_token(token)

    post_repo = PostRepository(session)
    announcement_repo = AnnouncementRepository(session)
    use_case = GetFeedUseCase(post_repo, announcement_repo)
    page = await use_case.execute(cursor=cursor, limit=min(limit, 50))

    posts = [_post_to_response(item) for item in page.items if isinstance(item, Post)]
    announcement_items = [_announcement_to_item(item) for item in page.items if isinstance(item, Announcement)]

    return FeedResponse(
        posts=posts,
        announcements=announcement_items,
        next_cursor=page.next_cursor,
        has_more=page.has_more,
    )
