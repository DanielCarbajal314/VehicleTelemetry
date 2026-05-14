import uuid

import pytest
from httpx import AsyncClient
from sqlmodel import select

from ..database import async_session
from ..persistency.database.models.vehicle_telemetry import VehicleTelemetry


VALID_PAYLOAD = {
    "vehicleId": "v-12",
    "timestamp": "2026-05-13T12:00:00Z",
    "lat": 37.41,
    "lon": -122.08,
    "batteryPct": 78,
    "speedMps": 1.2,
    "status": "moving",
    "errorCodes": [],
    "zoneEntered": None,
}


@pytest.mark.asyncio
async def test_create_vehicle_telemetry_returns_201_and_persists_row(
    http_client: AsyncClient,
):
    vid = f"create-{uuid.uuid4().hex[:8]}"
    payload = {**VALID_PAYLOAD, "vehicleId": vid}

    async with http_client as client:
        response = await client.post("/vehicle-telemetry", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["vehicleId"] == vid
    assert body["batteryPct"] == 78
    assert body["speedMps"] == 1.2
    assert body["status"] == "moving"
    assert body["errorCodes"] == []
    assert body["zoneEntered"] is None
    assert "id" in body

    async with async_session() as session:
        row = (
            await session.execute(
                select(VehicleTelemetry).where(VehicleTelemetry.id == body["id"])
            )
        ).scalars().first()
    assert row is not None
    assert str(row.id) == body["id"]
    assert row.vehicle_id == vid


@pytest.mark.asyncio
async def test_create_vehicle_telemetry_with_error_codes_and_zone(
    http_client: AsyncClient,
):
    payload = {
        **VALID_PAYLOAD,
        "vehicleId": f"zone-{uuid.uuid4().hex[:8]}",
        "errorCodes": ["E001", "E042"],
        "zoneEntered": "aisle_a",
    }

    async with http_client as client:
        response = await client.post("/vehicle-telemetry", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["errorCodes"] == ["E001", "E042"]
    assert body["zoneEntered"] == "aisle_a"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "field,value",
    [
        ("batteryPct", -1),
        ("batteryPct", 101),
        ("speedMps", -5.0),
        ("status", "flying"),
        ("zoneEntered", "depot-north"),
    ],
)
async def test_create_vehicle_telemetry_rejects_invalid_values(
    http_client: AsyncClient, field: str, value
):
    payload = {**VALID_PAYLOAD, field: value}

    async with http_client as client:
        response = await client.post("/vehicle-telemetry", json=payload)

    assert response.status_code == 422
