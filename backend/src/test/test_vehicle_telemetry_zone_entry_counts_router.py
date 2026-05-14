import uuid

import pytest
from httpx import AsyncClient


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
async def test_zone_entry_counts_returns_200(http_client: AsyncClient):
    async with http_client as client:
        response = await client.get("/vehicle-telemetry/zone-entry-counts")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_zone_entry_counts_counts_distinct_zone_visits(
    http_client: AsyncClient,
):
    vid = f"zec-{uuid.uuid4().hex[:8]}"
    timestamps = [
        "2026-05-13T10:00:00Z",
        "2026-05-13T10:00:01Z",
        "2026-05-13T10:00:02Z",
        "2026-05-13T10:00:03Z",
        "2026-05-13T10:00:04Z",
    ]
    zones = [
        "aisle_a",
        "aisle_a",
        "aisle_b",
        "aisle_a",
        "aisle_b",
    ]

    async with http_client as client:
        for ts, zone in zip(timestamps, zones):
            payload = {**VALID_PAYLOAD, "vehicleId": vid, "timestamp": ts, "zoneEntered": zone}
            resp = await client.post("/vehicle-telemetry", json=payload)
            assert resp.status_code == 201

        response = await client.get("/vehicle-telemetry/zone-entry-counts")

    assert response.status_code == 200
    body = response.json()
    by_zone = {row["zoneEntered"]: row["totalEntries"] for row in body}

    assert by_zone.get("aisle_a", 0) >= 2
    assert by_zone.get("aisle_b", 0) >= 2


@pytest.mark.asyncio
async def test_zone_entry_counts_includes_null_zone(http_client: AsyncClient):
    vid = f"zec-null-{uuid.uuid4().hex[:8]}"
    payload = {**VALID_PAYLOAD, "vehicleId": vid, "zoneEntered": None}

    async with http_client as client:
        resp = await client.post("/vehicle-telemetry", json=payload)
        assert resp.status_code == 201

        response = await client.get("/vehicle-telemetry/zone-entry-counts")

    assert response.status_code == 200
    body = response.json()
    null_rows = [row for row in body if row["zoneEntered"] is None]
    assert len(null_rows) == 1
    assert null_rows[0]["totalEntries"] >= 1
