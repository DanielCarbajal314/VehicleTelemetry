"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const Simulator_1 = require("./Simulator");
const baseUrl = process.env.BACKEND_URL ?? "http://backend:8000";
const simulator = new Simulator_1.Simulator(baseUrl, 50);
process.on("SIGINT", () => {
    simulator.stop();
    process.exit(0);
});
process.on("SIGTERM", () => {
    simulator.stop();
    process.exit(0);
});
simulator.start();
