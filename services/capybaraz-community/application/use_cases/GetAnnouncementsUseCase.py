from uuid import UUID

from domain.entities.Announcement import Announcement
from domain.ports.IAnnouncementRepository import IAnnouncementRepository


class GetAnnouncementsUseCase:
    def __init__(self, announcement_repo: IAnnouncementRepository) -> None:
        self._announcement_repo = announcement_repo

    async def execute(self, professional_user_id: UUID) -> list[Announcement]:
        return await self._announcement_repo.list_for_professional(professional_user_id)
