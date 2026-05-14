import { get } from "../../../shared/httpClient";

export interface VehicleLastSeen {
  vehicleId: string;
  secondsSinceLastReport: number;
}

export function getVehiclesLastSeen(): Promise<VehicleLastSeen[]> {
  return get<VehicleLastSeen[]>("/vehicle-telemetry/last-seen");
}
