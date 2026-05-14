import { useQuery } from "@tanstack/react-query";
import { getZoneEntryCounts, type ZoneEntryCount } from "../api/getZoneEntryCounts";

export function useZoneEntryCounts() {
  return useQuery<ZoneEntryCount[]>({
    queryKey: ["zone-entry-counts"],
    queryFn: getZoneEntryCounts,
    refetchInterval: 2000,
  });
}
