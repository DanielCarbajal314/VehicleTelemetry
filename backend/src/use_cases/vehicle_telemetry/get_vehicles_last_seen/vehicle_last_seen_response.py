from ...shared.base_data_transfer import BaseDataTransfer


class VehicleLastSeenResponse(BaseDataTransfer):
    vehicle_id: str
    seconds_since_last_report: float
