"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.Simulator = void 0;
const axios_1 = __importDefault(require("axios"));
const Vehicle_1 = require("./Vehicle");
const faker_1 = require("@faker-js/faker");
const MIN_SILENT_PCT = 0.10;
const MAX_SILENT_PCT = 0.15;
class Simulator {
    vehicles;
    client;
    tickInterval = null;
    silenceInterval = null;
    currentIndex = 0;
    constructor(baseUrl, vehicleCount) {
        this.client = axios_1.default.create({ baseURL: baseUrl, timeout: 5000 });
        this.vehicles = Array.from({ length: vehicleCount }, (_, i) => new Vehicle_1.Vehicle(i + 1));
    }
    start() {
        console.log(`Simulator started: ${this.vehicles.length} vehicles, 50 req/s → ${this.client.defaults.baseURL}`);
        this.enforceSilenceQuota();
        this.tickInterval = setInterval(() => this.sendTick(), 20);
        this.silenceInterval = setInterval(() => this.enforceSilenceQuota(), 5_000);
    }
    stop() {
        if (this.tickInterval) {
            clearInterval(this.tickInterval);
            this.tickInterval = null;
        }
        if (this.silenceInterval) {
            clearInterval(this.silenceInterval);
            this.silenceInterval = null;
        }
        console.log("Simulator stopped");
    }
    enforceSilenceQuota() {
        const total = this.vehicles.length;
        const target = faker_1.faker.number.int({
            min: Math.ceil(total * MIN_SILENT_PCT),
            max: Math.floor(total * MAX_SILENT_PCT),
        });
        const currentlySilent = this.vehicles.filter((v) => v.isSilent).length;
        const needed = target - currentlySilent;
        if (needed <= 0)
            return;
        const candidates = this.vehicles.filter((v) => !v.isSilent);
        const toSilence = faker_1.faker.helpers.arrayElements(candidates, {
            min: needed,
            max: needed,
        });
        for (const v of toSilence) {
            v.goSilent();
        }
    }
    async sendTick() {
        const vehicle = this.vehicles[this.currentIndex];
        this.currentIndex = (this.currentIndex + 1) % this.vehicles.length;
        if (vehicle.isSilent)
            return;
        const payload = vehicle.tick();
        try {
            await this.client.post("/vehicle-telemetry", payload);
        }
        catch (err) {
            const message = err instanceof Error ? err.message : String(err);
            console.error(`[${payload.vehicleId}] ${message}`);
        }
    }
}
exports.Simulator = Simulator;
