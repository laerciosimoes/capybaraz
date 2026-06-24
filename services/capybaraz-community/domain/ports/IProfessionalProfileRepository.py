from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.value_objects.VerificationStatus import VerificationStatus
from domain.value_objects.SubscriptionTier import SubscriptionTier


class IProfessionalProfileRepository(ABC):
    @abstractmethod
    async def create(self, profile: ProfessionalProfile) -> ProfessionalProfile: ...

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> ProfessionalProfile | None: ...

    @abstractmethod
    async def list_pending(self, limit: int = 50, offset: int = 0) -> list[ProfessionalProfile]: ...

    @abstractmethod
    async def update_verification_status(
        self,
        profile_id: UUID,
        status: VerificationStatus,
        rejection_reason: str | None = None,
    ) -> None: ...

    @abstractmethod
    async def update_subscription_tier(
        self,
        user_id: UUID,
        tier: SubscriptionTier,
    ) -> None: ...
