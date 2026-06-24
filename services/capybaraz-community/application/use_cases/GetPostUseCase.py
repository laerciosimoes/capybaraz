from uuid import UUID

from domain.entities.Post import Post
from domain.ports.IPostRepository import IPostRepository
from domain.value_objects.PostStatus import PostStatus


class GetPostUseCase:
    def __init__(self, post_repo: IPostRepository) -> None:
        self._post_repo = post_repo

    async def execute(self, post_id: UUID) -> Post:
        post = await self._post_repo.get_by_id(post_id)
        if not post or post.status != PostStatus.PUBLISHED:
            raise ValueError("Post not found")
        return post
