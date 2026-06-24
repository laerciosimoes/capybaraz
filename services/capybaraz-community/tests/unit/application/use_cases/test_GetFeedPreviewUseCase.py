from unittest.mock import AsyncMock

from application.use_cases.GetFeedPreviewUseCase import GetFeedPreviewUseCase


async def test_returns_posts_from_repo():
    post_repo = AsyncMock()
    post_repo.get_feed_preview = AsyncMock(return_value=["post1", "post2"])
    use_case = GetFeedPreviewUseCase(post_repo)
    result = await use_case.execute()
    assert result == ["post1", "post2"]
    post_repo.get_feed_preview.assert_awaited_once_with(limit=10)


async def test_returns_empty_list_when_no_posts():
    post_repo = AsyncMock()
    post_repo.get_feed_preview = AsyncMock(return_value=[])
    use_case = GetFeedPreviewUseCase(post_repo)
    result = await use_case.execute()
    assert result == []
