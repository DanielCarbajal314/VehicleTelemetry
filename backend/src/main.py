from .bootstrap import app
from .routers.vehicle_telemetry_router import router as vehicle_telemetry_router

app.include_router(vehicle_telemetry_router)
