from dataclasses import dataclass
from uuid import UUID

from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.value_objects.VerificationStatus import VerificationStatus


@dataclass
class VerifyProfessionalInput:
    profile_id: UUID
    approve: bool
    rejection_reason: str | None = None


class VerifyProfessionalUseCase:
    def __init__(self, prof_repo: IProfessionalProfileRepository) -> None:
        self._prof_repo = prof_repo

    async def execute(self, input: VerifyProfessionalInput) -> None:
        if not input.approve and not input.rejection_reason:
            raise ValueError("Rejection reason required when rejecting")

        status = VerificationStatus.VERIFIED if input.approve else VerificationStatus.REJECTED
        await self._prof_repo.update_verification_status(
            input.profile_id,
            status,
            rejection_reason=input.rejection_reason,
        )
