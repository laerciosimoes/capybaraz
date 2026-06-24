from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetFeedUseCase import FeedPage, GetFeedUseCase
from domain.entities.Announcement import Announcement
from domain.entities.Post import Post
from domain.value_objects.AnnouncementType import AnnouncementType
from domain.value_objects.PostType import PostType


def _post(**kwargs) -> Post:
    return Post(id=uuid4(), user_id=uuid4(), type=PostType.TIP, content="tip", **kwargs)


def _announcement(**kwargs) -> Announcement:
    return Announcement(
        id=uuid4(), professional_id=uuid4(),
        type=AnnouncementType.SERVICE, title="Ad", content="Ad content",
        **kwargs,
    )


def _use_case(posts=None, next_cursor=None, announcements=None):
    post_repo = AsyncMock()
    announcement_repo = AsyncMock()
    post_repo.get_feed_page = AsyncMock(return_value=(posts or [], next_cursor))
    announcement_repo.list_active_sample = AsyncMock(return_value=announcements or [])
    return GetFeedUseCase(post_repo, announcement_repo)


async def test_returns_empty_feed_when_no_posts():
    use_case = _use_case(posts=[], next_cursor=None)
    result = await use_case.execute()
    assert isinstance(result, FeedPage)
    assert result.items == []
    assert result.has_more is False
    assert result.next_cursor is None


async def test_has_more_true_when_next_cursor_exists():
    posts = [_post() for _ in range(20)]
    use_case = _use_case(posts=posts, next_cursor="cursor_xyz")
    result = await use_case.execute()
    assert result.has_more is True
    assert result.next_cursor == "cursor_xyz"


async def test_has_more_false_when_no_cursor():
    posts = [_post() for _ in range(5)]
    use_case = _use_case(posts=posts, next_cursor=None)
    result = await use_case.execute()
    assert result.has_more is False


async def test_announcement_injected_at_position_9_for_10_posts():
    posts = [_post() for _ in range(10)]
    ann = _announcement()
    use_case = _use_case(posts=posts, announcements=[ann])
    result = await use_case.execute()
    assert result.items[9] is ann


async def test_feed_contains_posts_and_announcement():
    posts = [_post() for _ in range(20)]
    ann = _announcement()
    use_case = _use_case(posts=posts, announcements=[ann])
    result = await use_case.execute()
    assert ann in result.items
    assert len([i for i in result.items if isinstance(i, Post)]) == 20


async def test_announcement_appended_when_feed_shorter_than_insert_position():
    posts = [_post() for _ in range(3)]
    ann = _announcement()
    use_case = _use_case(posts=posts, announcements=[ann])
    result = await use_case.execute()
    assert ann in result.items
