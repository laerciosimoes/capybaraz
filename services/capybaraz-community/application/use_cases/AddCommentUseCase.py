from dataclasses import dataclass
from uuid import UUID, uuid4

from domain.entities.Comment import Comment
from domain.ports.ICommentRepository import ICommentRepository
from domain.ports.IPostRepository import IPostRepository
from domain.services.FeedScoringService import FeedScoringService


@dataclass
class AddCommentInput:
    user_id: UUID
    post_id: UUID
    content: str


class AddCommentUseCase:
    def __init__(
        self,
        post_repo: IPostRepository,
        comment_repo: ICommentRepository,
        scoring: FeedScoringService,
    ) -> None:
        self._post_repo = post_repo
        self._comment_repo = comment_repo
        self._scoring = scoring

    async def execute(self, input: AddCommentInput) -> Comment:
        if not input.content.strip():
            raise ValueError("Comment cannot be empty")

        post = await self._post_repo.get_by_id(input.post_id)
        if not post:
            raise ValueError("Post not found")

        comment = Comment(
            id=uuid4(),
            post_id=input.post_id,
            user_id=input.user_id,
            content=input.content,
        )
        saved = await self._comment_repo.create(comment)
        await self._post_repo.update_counts(input.post_id, comments_delta=1)
        score = self._scoring.score(post)
        await self._post_repo.update_feed_score(input.post_id, score)
        return saved
