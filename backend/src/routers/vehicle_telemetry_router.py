from fastapi import APIRouter, Depends

from ..use_cases.vehicle_telemetry import (
    CreateVehicleTelemetryHandler,
    GetVehiclesLastSeenHandler,
    GetZoneEntryCountsHandler,
    VehicleLastSeenRequest,
    VehicleLastSeenResponse,
    VehicleTelemetryRequest,
    VehicleTelemetryResponse,
    ZoneEntryCountRequest,
    ZoneEntryCountResponse,
)

router = APIRouter(prefix="/vehicle-telemetry", tags=["vehicle-telemetry"])


@router.post("", response_model=VehicleTelemetryResponse, status_code=201)
async def create_vehicle_telemetry(
    request: VehicleTelemetryRequest,
    handler: CreateVehicleTelemetryHandler = Depends(),
) -> VehicleTelemetryResponse:
    return await handler.execute(request)


@router.get("/last-seen", response_model=list[VehicleLastSeenResponse])
async def get_vehicles_last_seen(
    handler: GetVehiclesLastSeenHandler = Depends(),
) -> list[VehicleLastSeenResponse]:
    return await handler.execute(VehicleLastSeenRequest())


@router.get("/zone-entry-counts", response_model=list[ZoneEntryCountResponse])
async def get_zone_entry_counts(
    handler: GetZoneEntryCountsHandler = Depends(),
) -> list[ZoneEntryCountResponse]:
    return await handler.execute(ZoneEntryCountRequest())
