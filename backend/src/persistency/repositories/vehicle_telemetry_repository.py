from dataclasses import dataclass

from sqlalchemy import case, func
from sqlmodel import select

from .base_repository import BaseRepository
from ..database.models.vehicle_telemetry import VehicleTelemetry


@dataclass(frozen=True)
class VehicleLastSeen:
    vehicle_id: str
    seconds_since_last_report: float


@dataclass(frozen=True)
class ZoneEntryCount:
    zone_entered: str | None
    total_entries: int


class VehicleTelemetryRepository(BaseRepository[VehicleTelemetry]):
    _entity_class = VehicleTelemetry

    async def get_seconds_since_last_report(self) -> list[VehicleLastSeen]:
        stmt = (
            select(
                VehicleTelemetry.vehicle_id,
                func.extract(
                    "epoch",
                    func.now() - func.max(VehicleTelemetry.timestamp),
                ).label("seconds_diff"),
            )
            .group_by(VehicleTelemetry.vehicle_id)
            .order_by(VehicleTelemetry.vehicle_id)
        )
        result = await self._session.execute(stmt)
        return [
            VehicleLastSeen(vehicle_id=row.vehicle_id, seconds_since_last_report=row.seconds_diff)
            for row in result.all()
        ]

    async def get_zone_entry_counts(self) -> list[ZoneEntryCount]:
        lag_zone = func.lag(VehicleTelemetry.zone_entered).over(
            partition_by=VehicleTelemetry.vehicle_id,
            order_by=VehicleTelemetry.timestamp,
        )
        is_new_zone = case(
            (VehicleTelemetry.zone_entered.is_distinct_from(lag_zone), 1),
            else_=0,
        ).label("is_new_zone")

        zone_changes = select(
            VehicleTelemetry.vehicle_id,
            VehicleTelemetry.zone_entered,
            VehicleTelemetry.timestamp,
            is_new_zone,
        ).cte("zone_changes")

        grp = func.sum(zone_changes.c.is_new_zone).over(
            partition_by=zone_changes.c.vehicle_id,
            order_by=zone_changes.c.timestamp,
        ).label("grp")

        grouped_zones = select(
            zone_changes.c.vehicle_id,
            zone_changes.c.zone_entered,
            zone_changes.c.timestamp,
            grp,
        ).cte("grouped_zones")

        distinct_visits = (
            select(
                grouped_zones.c.vehicle_id,
                grouped_zones.c.zone_entered,
                grouped_zones.c.grp,
            )
            .distinct()
            .subquery("t")
        )

        stmt = (
            select(
                distinct_visits.c.zone_entered,
                func.count().label("total_entries"),
            )
            .group_by(distinct_visits.c.zone_entered)
            .order_by(func.count().desc())
        )

        result = await self._session.execute(stmt)
        return [
            ZoneEntryCount(zone_entered=row.zone_entered, total_entries=row.total_entries)
            for row in result.all()
        ]
