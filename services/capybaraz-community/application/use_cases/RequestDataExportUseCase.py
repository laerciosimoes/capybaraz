from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from domain.entities.LGPDRequest import LGPDRequest
from domain.ports.ILGPDRepository import ILGPDRepository


@dataclass
class RequestDataExportOutput:
    request_id: UUID
    deadline_at: datetime


class RequestDataExportUseCase:
    def __init__(self, lgpd_repo: ILGPDRepository) -> None:
        self._lgpd_repo = lgpd_repo

    async def execute(self, user_id: UUID) -> RequestDataExportOutput:
        existing = await self._lgpd_repo.get_pending_request(user_id, "EXPORT")
        if existing:
            raise ValueError("A pending export request already exists")

        deadline = datetime.utcnow() + timedelta(days=15)
        request = LGPDRequest(
            id=uuid4(),
            user_id=user_id,
            type="EXPORT",
            status="PENDING",
            requested_at=datetime.utcnow(),
            deadline_at=deadline,
        )
        saved = await self._lgpd_repo.create_request(request)
        return RequestDataExportOutput(request_id=saved.id, deadline_at=saved.deadline_at)
