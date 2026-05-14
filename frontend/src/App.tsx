import { AnomalyDashboard } from "./components/AnomalyDashboard";
import { ZoneEnterDashboard } from "./components/ZoneEnterDashboard";

function App() {
  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <div className="mx-auto max-w-5xl px-6 py-10 flex flex-col gap-10">
        <h1 className="text-3xl font-bold text-center">
          Vehicle Telemetry Dashboard
        </h1>
        <AnomalyDashboard />
        <ZoneEnterDashboard />
      </div>
    </div>
  );
}

export default App;
