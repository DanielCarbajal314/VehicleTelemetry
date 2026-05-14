import axios, { AxiosInstance } from "axios";
import { Vehicle } from "./Vehicle";
import { faker } from "@faker-js/faker";

const MIN_SILENT_PCT = 0.10;
const MAX_SILENT_PCT = 0.15;

export class Simulator {
  private readonly vehicles: Vehicle[];
  private readonly client: AxiosInstance;
  private tickInterval: ReturnType<typeof setInterval> | null = null;
  private silenceInterval: ReturnType<typeof setInterval> | null = null;
  private currentIndex = 0;

  constructor(baseUrl: string, vehicleCount: number) {
    this.client = axios.create({ baseURL: baseUrl, timeout: 5000 });
    this.vehicles = Array.from(
      { length: vehicleCount },
      (_, i) => new Vehicle(i + 1),
    );
  }

  start(): void {
    console.log(
      `Simulator started: ${this.vehicles.length} vehicles, 50 req/s → ${this.client.defaults.baseURL}`,
    );
    this.enforceSilenceQuota();
    this.tickInterval = setInterval(() => this.sendTick(), 20);
    this.silenceInterval = setInterval(() => this.enforceSilenceQuota(), 5_000);
  }

  stop(): void {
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

  private enforceSilenceQuota(): void {
    const total = this.vehicles.length;
    const target = faker.number.int({
      min: Math.ceil(total * MIN_SILENT_PCT),
      max: Math.floor(total * MAX_SILENT_PCT),
    });
    const currentlySilent = this.vehicles.filter((v) => v.isSilent).length;
    const needed = target - currentlySilent;

    if (needed <= 0) return;

    const candidates = this.vehicles.filter((v) => !v.isSilent);
    const toSilence = faker.helpers.arrayElements(candidates, {
      min: needed,
      max: needed,
    });
    for (const v of toSilence) {
      v.goSilent();
    }
  }

  private async sendTick(): Promise<void> {
    const vehicle = this.vehicles[this.currentIndex];
    this.currentIndex = (this.currentIndex + 1) % this.vehicles.length;

    if (vehicle.isSilent) return;

    const payload = vehicle.tick();

    try {
      await this.client.post("/vehicle-telemetry", payload);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : String(err);
      console.error(`[${payload.vehicleId}] ${message}`);
    }
  }
}
