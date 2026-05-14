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
async def test_get_last_seen_returns_200(
    http_client: AsyncClient,
):
    async with http_client as client:
        response = await client.get("/vehicle-telemetry/last-seen")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_get_last_seen_returns_seconds_since_last_report(
    http_client: AsyncClient,
):
    uid = uuid.uuid4().hex[:8]
    vid_1 = f"ls-{uid}-01"
    vid_2 = f"ls-{uid}-02"

    payloads = [
        {**VALID_PAYLOAD, "vehicleId": vid_1},
        {**VALID_PAYLOAD, "vehicleId": vid_2},
    ]

    async with http_client as client:
        for p in payloads:
            await client.post("/vehicle-telemetry", json=p)
        response = await client.get("/vehicle-telemetry/last-seen")

    assert response.status_code == 200
    body = response.json()
    by_id = {row["vehicleId"]: row for row in body}

    assert vid_1 in by_id
    assert vid_2 in by_id

    for vid in (vid_1, vid_2):
        row = by_id[vid]
        assert isinstance(row["secondsSinceLastReport"], (int, float))
        assert row["secondsSinceLastReport"] >= 0
