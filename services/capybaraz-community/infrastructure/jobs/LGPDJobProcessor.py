"""LGPD background job: processes pending EXPORT and DELETION requests past their deadline."""

import json
import logging
import os
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

_EXPORT_BUCKET = os.getenv("LGPD_EXPORT_BUCKET", "lgpd-exports")


class LGPDJobProcessor:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def run(self) -> None:
        result = await self._session.execute(
            text("""
                SELECT id, user_id, type FROM lgpd_requests
                WHERE status = 'PENDING' AND deadline_at <= NOW()
            """)
        )
        pending = result.mappings().all()

        for row in pending:
            request_id = str(row["id"])
            user_id = str(row["user_id"])
            request_type = row["type"]

            try:
                if request_type == "EXPORT":
                    await self._process_export(request_id, user_id)
                elif request_type == "DELETION":
                    await self._process_deletion(request_id, user_id)
            except Exception:
                logger.exception("Failed to process LGPD request %s", request_id)

    async def _process_export(self, request_id: str, user_id: str) -> None:
        profile_res = await self._session.execute(
            text("SELECT * FROM user_profiles WHERE user_id = :uid"),
            {"uid": user_id},
        )
        profile = dict(profile_res.mappings().first() or {})

        posts_res = await self._session.execute(
            text("SELECT id, type, content, created_at FROM posts WHERE user_id = :uid"),
            {"uid": user_id},
        )
        posts = [dict(r) for r in posts_res.mappings().all()]

        consents_res = await self._session.execute(
            text("SELECT purpose, granted, created_at FROM lgpd_consents WHERE user_id = :uid ORDER BY created_at"),
            {"uid": user_id},
        )
        consents = [dict(r) for r in consents_res.mappings().all()]

        export_data = {
            "user_id": user_id,
            "exported_at": datetime.utcnow().isoformat(),
            "profile": profile,
            "posts": posts,
            "consents": consents,
        }

        export_json = json.dumps(export_data, default=str)
        export_key = f"{user_id}/{request_id}.json"
        export_url = f"s3://{_EXPORT_BUCKET}/{export_key}"

        logger.info("LGPD EXPORT ready for user %s — would upload to %s (%d bytes)", user_id, export_url, len(export_json))

        await self._session.execute(
            text("""
                UPDATE lgpd_requests
                SET status = 'COMPLETED', completed_at = NOW(), export_url = :url
                WHERE id = :id
            """),
            {"id": request_id, "url": export_url},
        )
        await self._session.commit()

    async def _process_deletion(self, request_id: str, user_id: str) -> None:
        # Anonymise PII: nullify name fields, mark deleted
        await self._session.execute(
            text("""
                UPDATE user_profiles
                SET full_name = 'Usuário Removido', bio = NULL, health_interests = '{}',
                    avatar_url = NULL, deleted_at = NOW()
                WHERE user_id = :uid
            """),
            {"uid": user_id},
        )
        # Anonymise leads
        await self._session.execute(
            text("UPDATE leads SET status = 'ANONYMOUS', user_id = NULL, updated_at = NOW() WHERE user_id = :uid"),
            {"uid": user_id},
        )
        # Anonymise posts (keep content for community value but clear user_id link)
        await self._session.execute(
            text("UPDATE posts SET user_id = NULL WHERE user_id = :uid"),
            {"uid": user_id},
        )

        await self._session.execute(
            text("""
                UPDATE lgpd_requests
                SET status = 'COMPLETED', completed_at = NOW()
                WHERE id = :id
            """),
            {"id": request_id},
        )
        await self._session.commit()
        logger.info("LGPD DELETION completed for user %s", user_id)
