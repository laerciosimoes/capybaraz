from dataclasses import dataclass
from uuid import UUID, uuid4

from domain.entities.Post import Post
from domain.ports.IPostRepository import IPostRepository
from domain.services.FeedScoringService import FeedScoringService
from domain.value_objects.PostType import PostType


@dataclass
class CreatePostInput:
    user_id: UUID
    type: PostType
    content: str
    title: str | None = None


class CreatePostUseCase:
    def __init__(self, post_repo: IPostRepository, scoring: FeedScoringService) -> None:
        self._post_repo = post_repo
        self._scoring = scoring

    async def execute(self, input: CreatePostInput) -> Post:
        if not input.content.strip():
            raise ValueError("Post content cannot be empty")

        post = Post(
            id=uuid4(),
            user_id=input.user_id,
            type=input.type,
            title=input.title,
            content=input.content,
        )
        post.feed_score = self._scoring.score(post)
        return await self._post_repo.create(post)
