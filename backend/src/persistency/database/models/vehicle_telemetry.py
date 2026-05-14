from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field

from .base.base_uuid_model import BaseUUIDModel


class VehicleStatus(StrEnum):
    """High-level operational state reported by a vehicle."""

    MOVING = "moving"
    IDLE = "idle"
    CHARGING = "charging"
    OFFLINE = "offline"
    ERROR = "error"


class Zone(StrEnum):
    """Warehouse zones a vehicle can be reported as having entered."""

    INBOUND_DOCK_A = "inbound_dock_a"
    INBOUND_DOCK_B = "inbound_dock_b"
    RECEIVING_STAGING = "receiving_staging"
    AISLE_A = "aisle_a"
    AISLE_B = "aisle_b"
    AISLE_C = "aisle_c"
    HIGH_BAY_1 = "high_bay_1"
    HIGH_BAY_2 = "high_bay_2"
    BULK_STORAGE = "bulk_storage"
    PICK_ZONE_1 = "pick_zone_1"
    PICK_ZONE_2 = "pick_zone_2"
    PACK_STATION = "pack_station"
    SORT_BELT = "sort_belt"
    OUTBOUND_DOCK_A = "outbound_dock_a"
    OUTBOUND_DOCK_B = "outbound_dock_b"
    SHIPPING_STAGING = "shipping_staging"
    CHARGING_BAY_1 = "charging_bay_1"
    CHARGING_BAY_2 = "charging_bay_2"
    CHARGING_BAY_3 = "charging_bay_3"
    MAINTENANCE_BAY = "maintenance_bay"


class VehicleTelemetry(BaseUUIDModel, table=True):
    """A single telemetry reading reported by a vehicle at a given timestamp."""

    vehicle_id: str = Field(index=True, max_length=64)
    timestamp: datetime = Field(index=True)
    lat: float
    lon: float
    battery_pct: int = Field(ge=0, le=100)
    speed_mps: float = Field(ge=0)
    status: VehicleStatus = Field(index=True)
    error_codes: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSONB, nullable=False),
    )
    zone_entered: Zone | None = Field(default=None)
