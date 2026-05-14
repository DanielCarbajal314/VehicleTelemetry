import { useZoneEntryCounts } from "./hooks/useZoneEntryCounts";

export function ZoneEnterDashboard() {
  const { data: zones, isLoading, isError } = useZoneEntryCounts();

  if (isLoading) return <p className="text-gray-400">Loading...</p>;
  if (isError) return <p className="text-red-400">Failed to load data.</p>;

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Zone Entry Counts</h2>
      <div className="overflow-x-auto rounded-lg">
        <table className="w-full text-sm text-left">
          <thead className="bg-gray-800 text-gray-300 uppercase text-xs">
            <tr>
              <th className="px-4 py-3">Zone</th>
              <th className="px-4 py-3 text-right">Total Entries</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            {zones?.map((z) => (
              <tr key={z.zoneEntered ?? "__null"} className="bg-gray-900 hover:bg-gray-800">
                <td className="px-4 py-2">{z.zoneEntered ?? "No zone"}</td>
                <td className="px-4 py-2 text-right font-mono">{z.totalEntries}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
