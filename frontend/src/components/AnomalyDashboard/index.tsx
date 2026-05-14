import { useState } from "react";
import { useVehiclesLastSeen } from "./hooks/useVehiclesLastSeen";

export function AnomalyDashboard() {
  const { data: vehicles, isLoading, isError } = useVehiclesLastSeen();
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  if (isLoading) return <p className="text-gray-400">Loading...</p>;
  if (isError) return <p className="text-red-400">Failed to load data.</p>;

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Vehicle Status</h2>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
        {vehicles?.map((v) => {
          const isOffline = v.secondsSinceLastReport > 2;
          return (
            <div
              key={v.vehicleId}
              className="relative flex items-center gap-2 rounded-lg bg-gray-800 px-3 py-2"
              onMouseEnter={() => isOffline && setHoveredId(v.vehicleId)}
              onMouseLeave={() => setHoveredId(null)}
            >
              <span
                className={`h-3 w-3 rounded-full shrink-0 ${
                  isOffline ? "bg-red-500" : "bg-green-500"
                }`}
              />
              <span className="text-sm truncate">{v.vehicleId}</span>

              {hoveredId === v.vehicleId && (
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-max rounded bg-gray-700 px-3 py-1.5 text-xs text-gray-100 shadow-lg z-10">
                  Connection lost for more than {Math.round(v.secondsSinceLastReport)}s
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
