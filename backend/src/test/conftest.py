import pytest_asyncio  # noqa: F401
from httpx import ASGITransport, AsyncClient
import pytest

from ..main import app
from ..database import async_session
from ..persistency.database.models.vehicle_telemetry import VehicleTelemetry
from sqlmodel import delete


@pytest.fixture
def http_client() -> AsyncClient:
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")

