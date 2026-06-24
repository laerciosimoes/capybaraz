"""Integration test: create post + answer + verify lead creation logic."""

from unittest.mock import AsyncMock
from uuid import uuid4
from datetime import date

import pytest

from application.use_cases.AnswerQuestionUseCase import AnswerQuestionInput, AnswerQuestionUseCase
from domain.entities.Post import Post
from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.value_objects.PostType import PostType
from domain.value_objects.PostStatus import PostStatus
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus
from domain.value_objects.CredentialBody import CredentialBody


def _make_post(user_id=None):
    return Post(
        id=uuid4(),
        user_id=user_id or uuid4(),
        type=PostType.QUESTION,
        content="Como melhorar minha saúde?",
        status=PostStatus.PUBLISHED,
        feed_score=0.5,
    )


def _make_professional(user_id=None):
    return ProfessionalProfile(
        id=uuid4(),
        user_id=user_id or uuid4(),
        specialties=["medicina"],
        credential_number="CRM-12345",
        credential_body=CredentialBody.CRM,
        credential_state="SP",
        verification_status=VerificationStatus.VERIFIED,
        subscription_tier=SubscriptionTier.PRO,
    )


@pytest.mark.asyncio
async def test_answer_creates_lead_when_eligible():
    prof = _make_professional()
    post = _make_post()

    answer_repo = AsyncMock()
    post_repo = AsyncMock()
    prof_repo = AsyncMock()
    lead_repo = AsyncMock()
    lead_eligibility = AsyncMock()
    scoring = AsyncMock()

    prof_repo.get_by_user_id.return_value = prof
    post_repo.get_by_id.return_value = post
    answer_repo.has_answered.return_value = False
    answer_repo.create.return_value = AsyncMock(id=uuid4(), post_id=post.id, professional_id=prof.user_id, user_id=post.user_id, content="Orientação")
    post_repo.update_counts.return_value = None
    post_repo.update_feed_score.return_value = None
    lead_repo.count_cycle.return_value = 0
    lead_eligibility.is_eligible.return_value = True
    lead_repo.create.return_value = None
    scoring.score.return_value = 0.6

    use_case = AnswerQuestionUseCase(answer_repo, post_repo, prof_repo, lead_repo, lead_eligibility, scoring)
    await use_case.execute(
        AnswerQuestionInput(
            professional_user_id=prof.user_id,
            post_id=post.id,
            content="Orientação profissional",
            question_author_id=post.user_id,
        )
    )

    lead_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_answer_skips_lead_when_not_eligible():
    prof = _make_professional()
    post = _make_post()

    answer_repo = AsyncMock()
    post_repo = AsyncMock()
    prof_repo = AsyncMock()
    lead_repo = AsyncMock()
    lead_eligibility = AsyncMock()
    scoring = AsyncMock()

    prof_repo.get_by_user_id.return_value = prof
    post_repo.get_by_id.return_value = post
    answer_repo.has_answered.return_value = False
    answer_repo.create.return_value = AsyncMock(id=uuid4(), post_id=post.id, professional_id=prof.user_id, user_id=post.user_id, content="Orientação")
    post_repo.update_counts.return_value = None
    post_repo.update_feed_score.return_value = None
    lead_repo.count_cycle.return_value = 0
    lead_eligibility.is_eligible.return_value = False  # LGPD consent not granted
    scoring.score.return_value = 0.6

    use_case = AnswerQuestionUseCase(answer_repo, post_repo, prof_repo, lead_repo, lead_eligibility, scoring)
    await use_case.execute(
        AnswerQuestionInput(
            professional_user_id=prof.user_id,
            post_id=post.id,
            content="Orientação profissional",
            question_author_id=post.user_id,
        )
    )

    lead_repo.create.assert_not_called()
