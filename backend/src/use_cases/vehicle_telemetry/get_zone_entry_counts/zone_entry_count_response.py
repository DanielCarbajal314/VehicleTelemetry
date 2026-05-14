from ...shared.base_data_transfer import BaseDataTransfer


class ZoneEntryCountResponse(BaseDataTransfer):
    zone_entered: str | None
    total_entries: int
