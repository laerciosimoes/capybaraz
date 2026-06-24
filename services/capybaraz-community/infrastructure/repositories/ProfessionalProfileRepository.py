from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.ProfessionalProfile import ProfessionalProfile
from domain.ports.IProfessionalProfileRepository import IProfessionalProfileRepository
from domain.value_objects.CredentialBody import CredentialBody
from domain.value_objects.SubscriptionTier import SubscriptionTier
from domain.value_objects.VerificationStatus import VerificationStatus


class ProfessionalProfileRepository(IProfessionalProfileRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, profile: ProfessionalProfile) -> ProfessionalProfile:
        await self._session.execute(
            text("""
                INSERT INTO professional_profiles
                  (id, user_id, specialties, credential_number, credential_body, credential_state,
                   verification_status, subscription_tier, website, linkedin, created_at, updated_at)
                VALUES
                  (:id, :user_id, :specialties, :credential_number, :credential_body, :credential_state,
                   :verification_status, :subscription_tier, :website, :linkedin, :created_at, :updated_at)
            """),
            {
                "id": str(profile.id),
                "user_id": str(profile.user_id),
                "specialties": profile.specialties,
                "credential_number": profile.credential_number,
                "credential_body": profile.credential_body.value,
                "credential_state": profile.credential_state,
                "verification_status": profile.verification_status.value,
                "subscription_tier": profile.subscription_tier.value,
                "website": profile.website,
                "linkedin": profile.linkedin,
                "created_at": profile.created_at,
                "updated_at": profile.updated_at,
            },
        )
        await self._session.commit()
        return profile

    async def get_by_user_id(self, user_id: UUID) -> ProfessionalProfile | None:
        result = await self._session.execute(
            text("SELECT * FROM professional_profiles WHERE user_id = :user_id"),
            {"user_id": str(user_id)},
        )
        row = result.mappings().first()
        return self._to_entity(row) if row else None

    async def list_pending(self, limit: int = 50, offset: int = 0) -> list[ProfessionalProfile]:
        result = await self._session.execute(
            text("""
                SELECT * FROM professional_profiles
                WHERE verification_status = 'PENDING'
                ORDER BY created_at ASC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset},
        )
        return [self._to_entity(r) for r in result.mappings().all()]

    async def update_verification_status(
        self,
        profile_id: UUID,
        status: VerificationStatus,
        rejection_reason: str | None = None,
    ) -> None:
        verified_at = datetime.utcnow() if status == VerificationStatus.VERIFIED else None
        await self._session.execute(
            text("""
                UPDATE professional_profiles
                SET verification_status = :status,
                    rejection_reason = :rejection_reason,
                    verified_at = :verified_at,
                    updated_at = now()
                WHERE id = :id
            """),
            {
                "id": str(profile_id),
                "status": status.value,
                "rejection_reason": rejection_reason,
                "verified_at": verified_at,
            },
        )
        await self._session.commit()

    async def update_subscription_tier(self, user_id: UUID, tier: SubscriptionTier) -> None:
        await self._session.execute(
            text("""
                UPDATE professional_profiles
                SET subscription_tier = :tier, updated_at = now()
                WHERE user_id = :user_id
            """),
            {"user_id": str(user_id), "tier": tier.value},
        )
        await self._session.commit()

    @staticmethod
    def _to_entity(row: dict) -> ProfessionalProfile:  # type: ignore[type-arg]
        return ProfessionalProfile(
            id=UUID(str(row["id"])),
            user_id=UUID(str(row["user_id"])),
            specialties=list(row.get("specialties") or []),
            credential_number=row["credential_number"],
            credential_body=CredentialBody(row["credential_body"]),
            credential_state=row["credential_state"],
            verification_status=VerificationStatus(row["verification_status"]),
            subscription_tier=SubscriptionTier(row["subscription_tier"]),
            website=row.get("website"),
            linkedin=row.get("linkedin"),
            rejection_reason=row.get("rejection_reason"),
            verified_at=row.get("verified_at"),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
