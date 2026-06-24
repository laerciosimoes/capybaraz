from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.Answer import Answer


class IAnswerRepository(ABC):
    @abstractmethod
    async def create(self, answer: Answer) -> Answer: ...

    @abstractmethod
    async def get_by_post_id(self, post_id: UUID) -> list[Answer]: ...

    @abstractmethod
    async def has_answered(self, post_id: UUID, professional_id: UUID) -> bool: ...
