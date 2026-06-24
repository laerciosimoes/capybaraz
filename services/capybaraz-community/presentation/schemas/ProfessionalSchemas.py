from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.VerificationStatus import VerificationStatus
from domain.value_objects.SubscriptionTier import SubscriptionTier


class RegisterProfessionalRequest(BaseModel):
    specialties: list[str] = Field(..., min_length=1)
    credential_number: str = Field(..., min_length=3, max_length=50)
    credential_body: CredentialBody
    credential_state: str = Field(..., min_length=2, max_length=2)
    website: str | None = None
    linkedin: str | None = None


class ProfessionalProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    specialties: list[str]
    credential_number: str
    credential_body: CredentialBody
    credential_state: str
    verification_status: VerificationStatus
    subscription_tier: SubscriptionTier
    website: str | None
    linkedin: str | None
    verified_at: datetime | None
    created_at: datetime


class VerifyProfessionalRequest(BaseModel):
    approve: bool
    rejection_reason: str | None = None
