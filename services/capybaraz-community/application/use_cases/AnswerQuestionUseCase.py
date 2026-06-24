from dataclasses import dataclass
from datetime import date
from uuid import UUID, uuid4

from domain.entities.Answer import Answer
from domain.entities.Lead import Lead
from domain.ports.IAnswerRepository import IAnswerRepository
from domain.ports.ILeadRepository import ILeadRepository
from domain.ports.IPostRepository import IPostRepository
from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.services.FeedScoringService import FeedScoringService
from domain.services.LeadEligibilityService import LeadEligibilityService
from domain.value_objects.LeadSource import LeadSource
from domain.value_objects.PostType import PostType
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus
from infrastructure.external.FinanceClient import PLAN_LEAD_QUOTA, SubscriptionTier as FinanceTier


@dataclass
class AnswerQuestionInput:
    professional_user_id: UUID
    post_id: UUID
    content: str
    question_author_id: UUID


class AnswerQuestionUseCase:
    def __init__(
        self,
        answer_repo: IAnswerRepository,
        post_repo: IPostRepository,
        prof_repo: IProfessionalProfileRepository,
        lead_repo: ILeadRepository,
        lead_eligibility: LeadEligibilityService,
        scoring: FeedScoringService,
    ) -> None:
        self._answer_repo = answer_repo
        self._post_repo = post_repo
        self._prof_repo = prof_repo
        self._lead_repo = lead_repo
        self._lead_eligibility = lead_eligibility
        self._scoring = scoring

    async def execute(self, input: AnswerQuestionInput) -> Answer:
        prof = await self._prof_repo.get_by_user_id(input.professional_user_id)
        if not prof:
            raise PermissionError("Professional profile not found")
        if prof.verification_status != VerificationStatus.VERIFIED:
            raise PermissionError("Professional must be verified to answer questions")
        if prof.subscription_tier == SubscriptionTier.NONE:
            raise PermissionError("Active subscription required to answer questions")

        post = await self._post_repo.get_by_id(input.post_id)
        if not post or post.type != PostType.QUESTION:
            raise ValueError("Post not found or not a question")

        if await self._answer_repo.has_answered(input.post_id, input.professional_user_id):
            raise ValueError("Professional has already answered this question")

        answer = Answer(
            id=uuid4(),
            post_id=input.post_id,
            professional_id=input.professional_user_id,
            user_id=input.question_author_id,
            content=input.content,
        )
        saved = await self._answer_repo.create(answer)

        await self._post_repo.update_counts(
            input.post_id,
            answers_delta=1,
            has_professional_answer=True,
        )
        post.answers_count += 1
        post.has_professional_answer = True
        await self._post_repo.update_feed_score(input.post_id, self._scoring.score(post))

        finance_tier = FinanceTier(prof.subscription_tier.value)
        quota = PLAN_LEAD_QUOTA.get(finance_tier, 0)
        cycle_start = date.today().replace(day=1)
        used = await self._lead_repo.count_cycle(input.professional_user_id, cycle_start)
        eligible = await self._lead_eligibility.is_eligible(input.question_author_id)

        if eligible and (quota is None or used < quota):
            lead = Lead(
                id=uuid4(),
                professional_id=input.professional_user_id,
                user_id=input.question_author_id,
                post_id=input.post_id,
                source=LeadSource.ANSWER,
                cycle_start=cycle_start,
            )
            await self._lead_repo.create(lead)

        return saved
