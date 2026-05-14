import { useQuery } from "@tanstack/react-query";
import { getVehiclesLastSeen, type VehicleLastSeen } from "../api/getVehiclesLastSeen";

export function useVehiclesLastSeen() {
  return useQuery<VehicleLastSeen[]>({
    queryKey: ["vehicles-last-seen"],
    queryFn: getVehiclesLastSeen,
    refetchInterval: 2000,
  });
}
