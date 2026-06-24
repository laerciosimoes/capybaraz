import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.CreatePostUseCase import CreatePostInput, CreatePostUseCase
from domain.entities.Post import Post
from domain.services.FeedScoringService import FeedScoringService
from domain.value_objects.PostType import PostType


def _use_case():
    post_repo = AsyncMock()
    post_repo.create = AsyncMock(side_effect=lambda p: p)
    scoring = FeedScoringService()
    return CreatePostUseCase(post_repo, scoring), post_repo


async def test_creates_post_with_correct_fields():
    use_case, repo = _use_case()
    user_id = uuid4()
    result = await use_case.execute(CreatePostInput(user_id=user_id, type=PostType.TIP, content="My tip"))
    assert isinstance(result, Post)
    assert result.user_id == user_id
    assert result.type == PostType.TIP
    assert result.content == "My tip"
    repo.create.assert_awaited_once()


async def test_creates_question_post_with_title():
    use_case, _ = _use_case()
    result = await use_case.execute(
        CreatePostInput(user_id=uuid4(), type=PostType.QUESTION, content="How to lower HRV?", title="HRV Question")
    )
    assert result.title == "HRV Question"
    assert result.type == PostType.QUESTION


async def test_raises_if_content_empty():
    use_case, repo = _use_case()
    with pytest.raises(ValueError, match="Post content cannot be empty"):
        await use_case.execute(CreatePostInput(user_id=uuid4(), type=PostType.TIP, content=""))
    repo.create.assert_not_awaited()


async def test_raises_if_content_whitespace_only():
    use_case, repo = _use_case()
    with pytest.raises(ValueError, match="Post content cannot be empty"):
        await use_case.execute(CreatePostInput(user_id=uuid4(), type=PostType.TIP, content="   "))
    repo.create.assert_not_awaited()


async def test_post_gets_positive_feed_score():
    use_case, _ = _use_case()
    result = await use_case.execute(CreatePostInput(user_id=uuid4(), type=PostType.TIP, content="content"))
    assert result.feed_score > 0
