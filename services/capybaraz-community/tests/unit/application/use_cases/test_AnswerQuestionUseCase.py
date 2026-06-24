import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.AnswerQuestionUseCase import AnswerQuestionInput, AnswerQuestionUseCase
from domain.entities.Answer import Answer
from domain.entities.Post import Post
from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.services.FeedScoringService import FeedScoringService
from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.PostType import PostType
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus


def _prof(**kwargs) -> ProfessionalProfile:
    defaults: dict = {
        "verification_status": VerificationStatus.VERIFIED,
        "subscription_tier": SubscriptionTier.PRO,
    }
    defaults.update(kwargs)
    return ProfessionalProfile(
        id=uuid4(),
        user_id=uuid4(),
        specialties=["medicina"],
        credential_number="CRM-12345",
        credential_body=CredentialBody.CRM,
        credential_state="SP",
        **defaults,
    )


def _post(**kwargs) -> Post:
    defaults: dict = {"type": PostType.QUESTION}
    defaults.update(kwargs)
    return Post(id=uuid4(), user_id=uuid4(), content="question?", **defaults)


def _use_case(prof=None, post=None, already_answered=False, lead_eligible=False, cycle_used=0):
    answer_repo = AsyncMock()
    post_repo = AsyncMock()
    prof_repo = AsyncMock()
    lead_repo = AsyncMock()
    eligibility_svc = AsyncMock(spec=LeadEligibilityService)

    prof_repo.get_by_user_id = AsyncMock(return_value=prof)
    post_repo.get_by_id = AsyncMock(return_value=post)
    answer_repo.has_answered = AsyncMock(return_value=already_answered)
    answer_repo.create = AsyncMock(side_effect=lambda a: a)
    post_repo.update_counts = AsyncMock()
    post_repo.update_feed_score = AsyncMock()
    lead_repo.create = AsyncMock()
    lead_repo.count_cycle = AsyncMock(return_value=cycle_used)
    eligibility_svc.is_eligible = AsyncMock(return_value=lead_eligible)

    use_case = AnswerQuestionUseCase(
        answer_repo, post_repo, prof_repo, lead_repo, eligibility_svc, FeedScoringService()
    )
    return use_case, answer_repo, post_repo, lead_repo


def _input(prof: ProfessionalProfile, post: Post) -> AnswerQuestionInput:
    return AnswerQuestionInput(
        professional_user_id=prof.user_id,
        post_id=post.id,
        content="Here is my answer.",
        question_author_id=uuid4(),
    )


async def test_raises_if_professional_not_found():
    use_case, _, _, _ = _use_case(prof=None, post=_post())
    with pytest.raises(PermissionError, match="Professional profile not found"):
        await use_case.execute(AnswerQuestionInput(
            professional_user_id=uuid4(), post_id=uuid4(),
            content="answer", question_author_id=uuid4(),
        ))


async def test_raises_if_professional_not_verified():
    prof = _prof(verification_status=VerificationStatus.PENDING)
    use_case, _, _, _ = _use_case(prof=prof, post=_post())
    with pytest.raises(PermissionError, match="must be verified"):
        await use_case.execute(_input(prof, _post()))


async def test_raises_if_no_subscription():
    prof = _prof(subscription_tier=SubscriptionTier.NONE)
    use_case, _, _, _ = _use_case(prof=prof, post=_post())
    with pytest.raises(PermissionError, match="Active subscription required"):
        await use_case.execute(_input(prof, _post()))


async def test_raises_if_post_not_found():
    prof = _prof()
    use_case, _, _, _ = _use_case(prof=prof, post=None)
    with pytest.raises(ValueError, match="Post not found or not a question"):
        await use_case.execute(AnswerQuestionInput(
            professional_user_id=prof.user_id, post_id=uuid4(),
            content="answer", question_author_id=uuid4(),
        ))


async def test_raises_if_post_is_tip_not_question():
    prof = _prof()
    tip = _post(type=PostType.TIP)
    use_case, _, _, _ = _use_case(prof=prof, post=tip)
    with pytest.raises(ValueError, match="Post not found or not a question"):
        await use_case.execute(_input(prof, tip))


async def test_raises_if_already_answered():
    prof = _prof()
    post = _post()
    use_case, _, _, _ = _use_case(prof=prof, post=post, already_answered=True)
    with pytest.raises(ValueError, match="already answered"):
        await use_case.execute(_input(prof, post))


async def test_happy_path_creates_answer_and_updates_post():
    prof = _prof()
    post = _post()
    use_case, answer_repo, post_repo, _ = _use_case(prof=prof, post=post)
    result = await use_case.execute(_input(prof, post))
    assert isinstance(result, Answer)
    assert result.post_id == post.id
    answer_repo.create.assert_awaited_once()
    post_repo.update_counts.assert_awaited_once_with(post.id, answers_delta=1, has_professional_answer=True)
    post_repo.update_feed_score.assert_awaited_once()


async def test_creates_lead_when_eligible_and_under_quota():
    prof = _prof(subscription_tier=SubscriptionTier.PRO)
    post = _post()
    use_case, _, _, lead_repo = _use_case(prof=prof, post=post, lead_eligible=True, cycle_used=5)
    await use_case.execute(_input(prof, post))
    lead_repo.create.assert_awaited_once()


async def test_skips_lead_when_not_eligible():
    prof = _prof(subscription_tier=SubscriptionTier.PRO)
    post = _post()
    use_case, _, _, lead_repo = _use_case(prof=prof, post=post, lead_eligible=False)
    await use_case.execute(_input(prof, post))
    lead_repo.create.assert_not_awaited()


async def test_skips_lead_when_quota_exhausted():
    prof = _prof(subscription_tier=SubscriptionTier.PRO)
    post = _post()
    # PRO quota is 30; use 30 means exhausted
    use_case, _, _, lead_repo = _use_case(prof=prof, post=post, lead_eligible=True, cycle_used=30)
    await use_case.execute(_input(prof, post))
    lead_repo.create.assert_not_awaited()


async def test_clinic_tier_has_unlimited_quota():
    prof = _prof(subscription_tier=SubscriptionTier.CLINIC)
    post = _post()
    # Very high cycle usage — should still create lead with CLINIC (quota=None)
    use_case, _, _, lead_repo = _use_case(prof=prof, post=post, lead_eligible=True, cycle_used=1000)
    await use_case.execute(_input(prof, post))
    lead_repo.create.assert_awaited_once()
