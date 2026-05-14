import { faker } from "@faker-js/faker";

const STATUSES = ["moving", "idle", "charging", "offline", "error"] as const;

const ZONES = [
  "inbound_dock_a",
  "inbound_dock_b",
  "receiving_staging",
  "aisle_a",
  "aisle_b",
  "aisle_c",
  "high_bay_1",
  "high_bay_2",
  "bulk_storage",
  "pick_zone_1",
  "pick_zone_2",
  "pack_station",
  "sort_belt",
  "outbound_dock_a",
  "outbound_dock_b",
  "shipping_staging",
  "charging_bay_1",
  "charging_bay_2",
  "charging_bay_3",
  "maintenance_bay",
] as const;

const ERROR_CODES = ["E001", "E002", "E003", "E010", "E042", "E100", "E200"];

type Status = (typeof STATUSES)[number];
type Zone = (typeof ZONES)[number];

export interface TelemetryPayload {
  vehicleId: string;
  timestamp: string;
  lat: number;
  lon: number;
  batteryPct: number;
  speedMps: number;
  status: Status;
  errorCodes: string[];
  zoneEntered: Zone | null;
}

export class Vehicle {
  readonly id: string;
  private lat: number;
  private lon: number;
  private batteryPct: number;
  private speedMps: number;
  private status: Status;
  private zone: Zone | null;
  private zoneLockedUntil: number;
  private silentUntil: number;

  constructor(index: number) {
    this.id = `vehicle_${index}`;
    this.lat = faker.location.latitude({ min: 37.0, max: 38.0 });
    this.lon = faker.location.longitude({ min: -122.5, max: -121.5 });
    this.batteryPct = faker.number.int({ min: 50, max: 100 });
    this.speedMps = 0;
    this.status = "idle";
    this.zone = faker.helpers.arrayElement([...ZONES]);
    this.zoneLockedUntil = Date.now() + this.randomZoneDurationMs();
    this.silentUntil = 0;
  }

  get isSilent(): boolean {
    return Date.now() < this.silentUntil;
  }

  goSilent(): void {
    this.silentUntil = Date.now() + 60_000;
    console.log(`[${this.id}] going silent for 60s`);
  }

  tick(): TelemetryPayload {
    this.status = faker.helpers.weightedArrayElement([
      { value: "moving" as Status, weight: 50 },
      { value: "idle" as Status, weight: 25 },
      { value: "charging" as Status, weight: 15 },
      { value: "offline" as Status, weight: 5 },
      { value: "error" as Status, weight: 5 },
    ]);

    if (this.status === "moving") {
      this.speedMps = faker.number.float({ min: 0.5, max: 3.0, fractionDigits: 2 });
      this.lat += faker.number.float({ min: -0.0001, max: 0.0001 });
      this.lon += faker.number.float({ min: -0.0001, max: 0.0001 });
    } else {
      this.speedMps = 0;
    }

    if (this.status === "charging") {
      this.batteryPct = Math.min(100, this.batteryPct + 1);
    } else if (this.status === "moving") {
      this.batteryPct = Math.max(0, this.batteryPct - 1);
    }

    if (Date.now() >= this.zoneLockedUntil) {
      this.zone = faker.helpers.arrayElement([...ZONES]);
      this.zoneLockedUntil = Date.now() + this.randomZoneDurationMs();
    }

    const errorCodes =
      this.status === "error"
        ? faker.helpers.arrayElements(ERROR_CODES, { min: 1, max: 3 })
        : [];

    return {
      vehicleId: this.id,
      timestamp: new Date().toISOString(),
      lat: this.lat,
      lon: this.lon,
      batteryPct: this.batteryPct,
      speedMps: this.speedMps,
      status: this.status,
      errorCodes,
      zoneEntered: this.zone,
    };
  }

  private randomZoneDurationMs(): number {
    return faker.number.int({ min: 5_000, max: 10_000 });
  }
}
