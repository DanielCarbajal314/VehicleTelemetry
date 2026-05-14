import { Simulator } from "./Simulator";

const baseUrl = process.env.BACKEND_URL ?? "http://backend:8000";
const simulator = new Simulator(baseUrl, 50);

process.on("SIGINT", () => {
  simulator.stop();
  process.exit(0);
});
process.on("SIGTERM", () => {
  simulator.stop();
  process.exit(0);
});

simulator.start();
