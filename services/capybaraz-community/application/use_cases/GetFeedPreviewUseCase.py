from domain.entities.Post import Post
from domain.ports.IPostRepository import IPostRepository


class GetFeedPreviewUseCase:
    """Returns the 10 most recent published posts for unauthenticated visitors."""

    def __init__(self, post_repo: IPostRepository) -> None:
        self._post_repo = post_repo

    async def execute(self) -> list[Post]:
        return await self._post_repo.get_feed_preview(limit=10)
