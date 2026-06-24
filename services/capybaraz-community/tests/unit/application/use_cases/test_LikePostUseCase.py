from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.LikePostUseCase import LikePostUseCase
from domain.entities.Post import Post
from domain.services.FeedScoringService import FeedScoringService
from domain.value_objects.PostType import PostType


def _post(**kwargs) -> Post:
    return Post(id=uuid4(), user_id=uuid4(), type=PostType.TIP, content="content", **kwargs)


def _use_case(like_created=True, post=None):
    post_repo = AsyncMock()
    like_repo = AsyncMock()
    like_repo.like = AsyncMock(return_value=like_created)
    post_repo.update_counts = AsyncMock()
    post_repo.update_feed_score = AsyncMock()
    post_repo.get_by_id = AsyncMock(return_value=post)
    scoring = FeedScoringService()
    return LikePostUseCase(post_repo, like_repo, scoring), post_repo, like_repo


async def test_new_like_updates_counts_and_score():
    post = _post()
    use_case, post_repo, _ = _use_case(like_created=True, post=post)
    await use_case.execute(uuid4(), post.id)
    post_repo.update_counts.assert_awaited_once_with(post.id, likes_delta=1)
    post_repo.update_feed_score.assert_awaited_once()


async def test_duplicate_like_skips_update():
    post = _post()
    use_case, post_repo, _ = _use_case(like_created=False, post=post)
    await use_case.execute(uuid4(), post.id)
    post_repo.update_counts.assert_not_awaited()
    post_repo.update_feed_score.assert_not_awaited()


async def test_skips_score_update_if_post_not_found_after_like():
    use_case, post_repo, _ = _use_case(like_created=True, post=None)
    await use_case.execute(uuid4(), uuid4())
    post_repo.update_counts.assert_awaited_once()
    post_repo.update_feed_score.assert_not_awaited()
