from dataclasses import dataclass
from uuid import UUID

from domain.ports.IContentReportRepository import IContentReportRepository
from domain.value_objects.ReportReason import ReportReason


@dataclass
class ReportContentInput:
    reporter_id: UUID
    post_id: UUID
    reason: ReportReason
    notes: str | None = None


class ReportContentUseCase:
    def __init__(self, report_repo: IContentReportRepository) -> None:
        self._report_repo = report_repo

    async def execute(self, input: ReportContentInput) -> None:
        await self._report_repo.create(
            reporter_id=input.reporter_id,
            post_id=input.post_id,
            reason=input.reason,
            notes=input.notes,
        )
