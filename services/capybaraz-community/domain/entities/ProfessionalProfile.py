from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from domain.value_objects.VerificationStatus import VerificationStatus
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.CredentialBody import CredentialBody


@dataclass
class ProfessionalProfile:
    id: UUID
    user_id: UUID
    specialties: list[str]
    credential_number: str
    credential_body: CredentialBody
    credential_state: str
    verification_status: VerificationStatus = VerificationStatus.PENDING
    subscription_tier: SubscriptionTier = SubscriptionTier.NONE
    website: str | None = None
    linkedin: str | None = None
    rejection_reason: str | None = None
    verified_at: datetime | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
