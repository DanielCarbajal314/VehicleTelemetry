"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Vehicle = void 0;
const faker_1 = require("@faker-js/faker");
const STATUSES = ["moving", "idle", "charging", "offline", "error"];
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
];
const ERROR_CODES = ["E001", "E002", "E003", "E010", "E042", "E100", "E200"];
class Vehicle {
    id;
    lat;
    lon;
    batteryPct;
    speedMps;
    status;
    zone;
    zoneLockedUntil;
    silentUntil;
    constructor(index) {
        this.id = `vehicle_${index}`;
        this.lat = faker_1.faker.location.latitude({ min: 37.0, max: 38.0 });
        this.lon = faker_1.faker.location.longitude({ min: -122.5, max: -121.5 });
        this.batteryPct = faker_1.faker.number.int({ min: 50, max: 100 });
        this.speedMps = 0;
        this.status = "idle";
        this.zone = faker_1.faker.helpers.arrayElement([...ZONES]);
        this.zoneLockedUntil = Date.now() + this.randomZoneDurationMs();
        this.silentUntil = 0;
    }
    get isSilent() {
        return Date.now() < this.silentUntil;
    }
    goSilent() {
        this.silentUntil = Date.now() + 60_000;
        console.log(`[${this.id}] going silent for 60s`);
    }
    tick() {
        this.status = faker_1.faker.helpers.weightedArrayElement([
            { value: "moving", weight: 50 },
            { value: "idle", weight: 25 },
            { value: "charging", weight: 15 },
            { value: "offline", weight: 5 },
            { value: "error", weight: 5 },
        ]);
        if (this.status === "moving") {
            this.speedMps = faker_1.faker.number.float({ min: 0.5, max: 3.0, fractionDigits: 2 });
            this.lat += faker_1.faker.number.float({ min: -0.0001, max: 0.0001 });
            this.lon += faker_1.faker.number.float({ min: -0.0001, max: 0.0001 });
        }
        else {
            this.speedMps = 0;
        }
        if (this.status === "charging") {
            this.batteryPct = Math.min(100, this.batteryPct + 1);
        }
        else if (this.status === "moving") {
            this.batteryPct = Math.max(0, this.batteryPct - 1);
        }
        if (Date.now() >= this.zoneLockedUntil) {
            this.zone = faker_1.faker.helpers.arrayElement([...ZONES]);
            this.zoneLockedUntil = Date.now() + this.randomZoneDurationMs();
        }
        const errorCodes = this.status === "error"
            ? faker_1.faker.helpers.arrayElements(ERROR_CODES, { min: 1, max: 3 })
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
    randomZoneDurationMs() {
        return faker_1.faker.number.int({ min: 5_000, max: 10_000 });
    }
}
exports.Vehicle = Vehicle;
