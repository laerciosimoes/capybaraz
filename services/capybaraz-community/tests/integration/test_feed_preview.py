"""Integration test: unauthenticated feed preview returns 200 with expected shape."""

import pytest

pytest.importorskip("asyncpg", reason="asyncpg not installed — integration test requires a real PostgreSQL database")

from httpx import AsyncClient, ASGITransport

from main import app


@pytest.mark.integration
@pytest.mark.asyncio
async def test_feed_preview_unauthenticated():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/feed/preview")

    assert response.status_code == 200
    body = response.json()
    assert "posts" in body
    assert isinstance(body["posts"], list)
