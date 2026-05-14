from ...shared.base_handler import BaseHandler
from ....persistency.database.models.vehicle_telemetry import VehicleTelemetry
from .vehicle_telemetry_request import VehicleTelemetryRequest
from .vehicle_telemetry_response import VehicleTelemetryResponse


class CreateVehicleTelemetryHandler(
    BaseHandler[VehicleTelemetryRequest, VehicleTelemetryResponse]
):
    async def execute(
        self, request: VehicleTelemetryRequest
    ) -> VehicleTelemetryResponse:
        entity = VehicleTelemetry(**request.model_dump())
        created = await self._unit_of_work.vehicle_telemetry.create(entity)
        return VehicleTelemetryResponse.model_validate(created)
