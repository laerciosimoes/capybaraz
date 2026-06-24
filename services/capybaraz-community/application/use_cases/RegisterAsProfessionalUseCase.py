from dataclasses import dataclass
from uuid import UUID, uuid4

from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.value_objects.CredentialBody import CredentialBody


@dataclass
class RegisterAsProfessionalInput:
    user_id: UUID
    specialties: list[str]
    credential_number: str
    credential_body: CredentialBody
    credential_state: str
    website: str | None = None
    linkedin: str | None = None


class RegisterAsProfessionalUseCase:
    def __init__(self, prof_repo: IProfessionalProfileRepository) -> None:
        self._prof_repo = prof_repo

    async def execute(self, input: RegisterAsProfessionalInput) -> ProfessionalProfile:
        existing = await self._prof_repo.get_by_user_id(input.user_id)
        if existing:
            raise ValueError("Professional profile already exists for this user")

        profile = ProfessionalProfile(
            id=uuid4(),
            user_id=input.user_id,
            specialties=input.specialties,
            credential_number=input.credential_number,
            credential_body=input.credential_body,
            credential_state=input.credential_state.upper(),
            website=input.website,
            linkedin=input.linkedin,
        )
        return await self._prof_repo.create(profile)
