import { get } from "../../../shared/httpClient";

export interface ZoneEntryCount {
  zoneEntered?: string;
  totalEntries: number;
}

export function getZoneEntryCounts(): Promise<ZoneEntryCount[]> {
  return get<ZoneEntryCount[]>("/vehicle-telemetry/zone-entry-counts");
}
