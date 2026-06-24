from abc import ABC, abstractmethod
from uuid import UUID

from domain.value_objects.ReportReason import ReportReason


class IContentReportRepository(ABC):
    @abstractmethod
    async def create(
        self,
        reporter_id: UUID,
        post_id: UUID,
        reason: ReportReason,
        notes: str | None = None,
    ) -> None: ...
