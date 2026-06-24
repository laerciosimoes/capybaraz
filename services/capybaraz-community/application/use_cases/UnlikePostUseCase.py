from uuid import UUID

from domain.ports.ILikeRepository import ILikeRepository
from domain.ports.IPostRepository import IPostRepository
from domain.services.FeedScoringService import FeedScoringService


class UnlikePostUseCase:
    def __init__(
        self,
        post_repo: IPostRepository,
        like_repo: ILikeRepository,
        scoring: FeedScoringService,
    ) -> None:
        self._post_repo = post_repo
        self._like_repo = like_repo
        self._scoring = scoring

    async def execute(self, user_id: UUID, post_id: UUID) -> None:
        removed = await self._like_repo.unlike(user_id, post_id)
        if removed:
            await self._post_repo.update_counts(post_id, likes_delta=-1)
            post = await self._post_repo.get_by_id(post_id)
            if post:
                score = self._scoring.score(post)
                await self._post_repo.update_feed_score(post_id, score)
