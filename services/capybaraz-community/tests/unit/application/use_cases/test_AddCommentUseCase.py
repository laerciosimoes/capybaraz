import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.AddCommentUseCase import AddCommentInput, AddCommentUseCase
from domain.entities.Comment import Comment
from domain.entities.Post import Post
from domain.services.FeedScoringService import FeedScoringService
from domain.value_objects.PostType import PostType


def _post(**kwargs) -> Post:
    return Post(id=uuid4(), user_id=uuid4(), type=PostType.TIP, content="tip content", **kwargs)


def _use_case(post=None):
    post_repo = AsyncMock()
    comment_repo = AsyncMock()
    post_repo.get_by_id = AsyncMock(return_value=post)
    post_repo.update_counts = AsyncMock()
    post_repo.update_feed_score = AsyncMock()
    comment_repo.create = AsyncMock(side_effect=lambda c: c)
    scoring = FeedScoringService()
    return AddCommentUseCase(post_repo, comment_repo, scoring), post_repo, comment_repo


async def test_adds_comment_to_existing_post():
    post = _post()
    use_case, post_repo, comment_repo = _use_case(post=post)
    user_id = uuid4()
    result = await use_case.execute(AddCommentInput(user_id=user_id, post_id=post.id, content="Great tip!"))
    assert isinstance(result, Comment)
    assert result.post_id == post.id
    assert result.user_id == user_id
    assert result.content == "Great tip!"
    comment_repo.create.assert_awaited_once()


async def test_update_counts_called_with_comments_delta():
    post = _post()
    use_case, post_repo, _ = _use_case(post=post)
    await use_case.execute(AddCommentInput(user_id=uuid4(), post_id=post.id, content="nice"))
    post_repo.update_counts.assert_awaited_once_with(post.id, comments_delta=1)


async def test_feed_score_updated_after_comment():
    post = _post()
    use_case, post_repo, _ = _use_case(post=post)
    await use_case.execute(AddCommentInput(user_id=uuid4(), post_id=post.id, content="nice"))
    post_repo.update_feed_score.assert_awaited_once()
    _, score_arg = post_repo.update_feed_score.call_args[0]
    assert isinstance(score_arg, float)
    assert score_arg > 0


async def test_raises_if_content_empty():
    use_case, _, comment_repo = _use_case(post=_post())
    with pytest.raises(ValueError, match="Comment cannot be empty"):
        await use_case.execute(AddCommentInput(user_id=uuid4(), post_id=uuid4(), content=""))
    comment_repo.create.assert_not_awaited()


async def test_raises_if_content_whitespace_only():
    use_case, _, comment_repo = _use_case(post=_post())
    with pytest.raises(ValueError, match="Comment cannot be empty"):
        await use_case.execute(AddCommentInput(user_id=uuid4(), post_id=uuid4(), content="   "))
    comment_repo.create.assert_not_awaited()


async def test_raises_if_post_not_found():
    use_case, _, comment_repo = _use_case(post=None)
    with pytest.raises(ValueError, match="Post not found"):
        await use_case.execute(AddCommentInput(user_id=uuid4(), post_id=uuid4(), content="hello"))
    comment_repo.create.assert_not_awaited()
