from ...shared.base_handler import BaseHandler
from .zone_entry_count_request import ZoneEntryCountRequest
from .zone_entry_count_response import ZoneEntryCountResponse


class GetZoneEntryCountsHandler(
    BaseHandler[ZoneEntryCountRequest, ZoneEntryCountResponse]
):
    async def execute(
        self, request: ZoneEntryCountRequest
    ) -> list[ZoneEntryCountResponse]:
        rows = await self._unit_of_work.vehicle_telemetry.get_zone_entry_counts()
        return [
            ZoneEntryCountResponse(
                zone_entered=row.zone_entered,
                total_entries=row.total_entries,
            )
            for row in rows
        ]
