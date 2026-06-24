from uuid import UUID

from domain.ports.ILGPDRepository import ILGPDRepository
from domain.value_objects.ConsentPurpose import ConsentPurpose


class GetConsentsUseCase:
    def __init__(self, lgpd_repo: ILGPDRepository) -> None:
        self._lgpd_repo = lgpd_repo

    async def execute(self, user_id: UUID) -> dict[ConsentPurpose, bool]:
        return await self._lgpd_repo.get_current_consents(user_id)
