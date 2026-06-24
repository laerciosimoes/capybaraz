from unittest.mock import AsyncMock
from uuid import uuid4

from application.use_cases.ReportContentUseCase import ReportContentInput, ReportContentUseCase
from domain.value_objects.ReportReason import ReportReason


async def test_delegates_to_repository():
    report_repo = AsyncMock()
    use_case = ReportContentUseCase(report_repo)
    reporter_id = uuid4()
    post_id = uuid4()
    await use_case.execute(
        ReportContentInput(
            reporter_id=reporter_id,
            post_id=post_id,
            reason=ReportReason.SPAM,
        )
    )
    report_repo.create.assert_awaited_once_with(
        reporter_id=reporter_id,
        post_id=post_id,
        reason=ReportReason.SPAM,
        notes=None,
    )


async def test_passes_optional_notes():
    report_repo = AsyncMock()
    use_case = ReportContentUseCase(report_repo)
    await use_case.execute(
        ReportContentInput(
            reporter_id=uuid4(),
            post_id=uuid4(),
            reason=ReportReason.MISINFORMATION,
            notes="This is misleading health advice",
        )
    )
    _, kwargs = report_repo.create.call_args
    assert kwargs["notes"] == "This is misleading health advice"
    assert kwargs["reason"] == ReportReason.MISINFORMATION
