from sqlalchemy.ext.asyncio import AsyncSession
from .repositories.vehicle_telemetry_repository import VehicleTelemetryRepository


class UnitOfWork:
    _session: AsyncSession
    vehicle_telemetry: VehicleTelemetryRepository

    def __init__(self, session: AsyncSession):
        self._session = session
        self.vehicle_telemetry = VehicleTelemetryRepository(session)
