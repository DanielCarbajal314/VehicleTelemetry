from ...shared.base_handler import BaseHandler
from .vehicle_last_seen_request import VehicleLastSeenRequest
from .vehicle_last_seen_response import VehicleLastSeenResponse


class GetVehiclesLastSeenHandler(
    BaseHandler[VehicleLastSeenRequest, VehicleLastSeenResponse]
):
    async def execute(
        self, request: VehicleLastSeenRequest
    ) -> list[VehicleLastSeenResponse]:
        rows = await self._unit_of_work.vehicle_telemetry.get_seconds_since_last_report()
        return [
            VehicleLastSeenResponse(
                vehicle_id=row.vehicle_id,
                seconds_since_last_report=row.seconds_since_last_report,
            )
            for row in rows
        ]
