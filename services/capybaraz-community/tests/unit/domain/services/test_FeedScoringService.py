from datetime import datetime, timedelta, timezone
from uuid import uuid4

from domain.entities.Post import Post
from domain.services.FeedScoringService import FeedScoringService
from domain.value_objects.PostType import PostType


def _post(**kwargs) -> Post:
    return Post(
        id=uuid4(),
        user_id=uuid4(),
        type=PostType.TIP,
        content="test content",
        **kwargs,
    )


def _now() -> datetime:
    return datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def test_score_brand_new_post_no_engagement():
    svc = FeedScoringService()
    now = _now()
    post = _post(created_at=now)
    score = svc.score(post, now=now)
    expected_recency = 1.0 / ((0 + 2) ** 1.5)
    assert abs(score - expected_recency) < 1e-9


def test_score_older_post_lower_than_newer():
    svc = FeedScoringService()
    now = _now()
    post_new = _post(created_at=now)
    post_old = _post(created_at=now - timedelta(hours=24))
    assert svc.score(post_new, now=now) > svc.score(post_old, now=now)


def test_score_engagement_boost():
    svc = FeedScoringService()
    now = _now()
    post = _post(created_at=now, likes_count=5, comments_count=3, answers_count=2)
    score = svc.score(post, now=now)
    recency = 1.0 / ((0 + 2) ** 1.5)
    engagement = 0.1 * (5 + 2 * 3 + 3 * 2)
    assert abs(score - (recency + engagement)) < 1e-9


def test_score_professional_boost_adds_0_3():
    svc = FeedScoringService()
    now = _now()
    post_with = _post(created_at=now, has_professional_answer=True)
    post_without = _post(created_at=now, has_professional_answer=False)
    diff = svc.score(post_with, now=now) - svc.score(post_without, now=now)
    assert abs(diff - 0.3) < 1e-9


def test_score_all_sorts_descending_and_mutates_feed_score():
    svc = FeedScoringService()
    now = _now()
    post_old = _post(created_at=now - timedelta(hours=48))
    post_new = _post(created_at=now)
    result = svc.score_all([post_old, post_new], now=now)
    assert result[0] is post_new
    assert result[1] is post_old
    assert result[0].feed_score > result[1].feed_score


def test_score_all_empty_list():
    svc = FeedScoringService()
    assert svc.score_all([]) == []


def test_score_with_naive_datetime_no_exception():
    svc = FeedScoringService()
    post = _post(created_at=datetime(2024, 1, 1, 0, 0, 0))
    score = svc.score(post, now=_now())
    assert score > 0
