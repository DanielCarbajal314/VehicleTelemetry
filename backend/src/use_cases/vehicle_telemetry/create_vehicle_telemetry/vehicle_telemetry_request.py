from __future__ import annotations

from datetime import datetime

from pydantic import Field

from ...shared.base_data_transfer import BaseDataTransfer
from ....persistency.database.models.vehicle_telemetry import VehicleStatus, Zone


class VehicleTelemetryRequest(BaseDataTransfer):
    vehicle_id: str
    timestamp: datetime
    lat: float
    lon: float
    battery_pct: int = Field(ge=0, le=100)
    speed_mps: float = Field(ge=0)
    status: VehicleStatus
    error_codes: list[str] = Field(default_factory=list)
    zone_entered: Zone | None = None
