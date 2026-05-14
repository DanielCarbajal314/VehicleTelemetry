from __future__ import annotations

from datetime import datetime
from uuid import UUID

from ...shared.base_data_transfer import BaseDataTransfer
from ....persistency.database.models.vehicle_telemetry import VehicleStatus, Zone


class VehicleTelemetryResponse(BaseDataTransfer):
    id: UUID
    vehicle_id: str
    timestamp: datetime
    lat: float
    lon: float
    battery_pct: int
    speed_mps: float
    status: VehicleStatus
    error_codes: list[str]
    zone_entered: Zone | None
