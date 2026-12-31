import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from uae_sovereign_rag.config import Settings, get_settings
from uae_sovereign_rag.main import create_app


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_health_returns_ok_and_request_id():
    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["azure_region"] == "uaenorth"
    assert "x-request-id" in response.headers


@pytest.mark.asyncio
async def test_health_preserves_caller_request_id():
    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health", headers={"X-Request-ID": "trace-123"})

    assert response.status_code == 200
    assert response.headers["x-request-id"] == "trace-123"


def test_prod_rejects_mock_auth():
    with pytest.raises(ValidationError):
        Settings(environment="prod", auth_mode="mock")


def test_non_uae_region_rejected():
    with pytest.raises(ValidationError):
        Settings(azure_region="eastus")
