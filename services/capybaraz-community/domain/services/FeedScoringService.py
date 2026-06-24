from datetime import datetime, timezone

from domain.entities.Post import Post


class FeedScoringService:
    """Computes deterministic feed scores per research.md §4.

    score = recency_score + engagement_boost + professional_boost
      recency_score   = 1 / (hours_since_created + 2)^1.5
      engagement_boost = 0.1 * (likes + 2*comments + 3*answers)
      professional_boost = 0.3 if post has >= 1 professional answer
    """

    def score(self, post: Post, now: datetime | None = None) -> float:
        reference = now or datetime.now(tz=timezone.utc)
        created = post.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)

        hours = max((reference - created).total_seconds() / 3600, 0)
        recency = 1.0 / ((hours + 2) ** 1.5)

        engagement = 0.1 * (post.likes_count + 2 * post.comments_count + 3 * post.answers_count)
        professional = 0.3 if post.has_professional_answer else 0.0

        return recency + engagement + professional

    def score_all(self, posts: list[Post], now: datetime | None = None) -> list[Post]:
        for post in posts:
            post.feed_score = self.score(post, now)
        return sorted(posts, key=lambda p: p.feed_score, reverse=True)
