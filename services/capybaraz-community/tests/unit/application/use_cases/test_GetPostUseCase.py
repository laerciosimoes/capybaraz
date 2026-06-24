import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.GetPostUseCase import GetPostUseCase
from domain.entities.Post import Post
from domain.value_objects.PostStatus import PostStatus
from domain.value_objects.PostType import PostType


def _post(**kwargs) -> Post:
    return Post(id=uuid4(), user_id=uuid4(), type=PostType.TIP, content="content", **kwargs)


def _use_case(post=None):
    post_repo = AsyncMock()
    post_repo.get_by_id = AsyncMock(return_value=post)
    return GetPostUseCase(post_repo)


async def test_returns_published_post():
    post = _post(status=PostStatus.PUBLISHED)
    use_case = _use_case(post=post)
    result = await use_case.execute(post.id)
    assert result is post


async def test_raises_if_post_not_found():
    use_case = _use_case(post=None)
    with pytest.raises(ValueError, match="Post not found"):
        await use_case.execute(uuid4())


async def test_raises_if_post_is_hidden():
    post = _post(status=PostStatus.HIDDEN)
    use_case = _use_case(post=post)
    with pytest.raises(ValueError, match="Post not found"):
        await use_case.execute(post.id)


async def test_raises_if_post_is_deleted():
    post = _post(status=PostStatus.DELETED)
    use_case = _use_case(post=post)
    with pytest.raises(ValueError, match="Post not found"):
        await use_case.execute(post.id)
