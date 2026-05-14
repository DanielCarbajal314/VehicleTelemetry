# Architecture Decision Record

## Context

A vehicle telemetry platform that ingests high-frequency events from a fleet of vehicles, persists them, and surfaces real-time dashboards (anomalies + zone activity) to operators.

## Most important decisions

### 1. PostgreSQL as the primary store, event-log shape (no in-place updates)

Vehicles emit a continuous stream of telemetry. The workload is **write-heavy with concurrent bursts**, and the data is naturally an immutable log of events. I chose Postgres because it handles concurrent writes well, and I model every reading as an append-only row in `vehicle_telemetry` — I never `UPDATE` a vehicle's "current state."

Dashboard values (last seen, zone-entry counts) are computed as **projections / aggregations over that event log** (`MAX(timestamp)`, `LAG()` window functions for distinct zone visits, etc.). This keeps the write path simple and decouples ingestion from query shape — a new dashboard is just a new SELECT.

### 2. Polling instead of WebSockets

The frontend polls `GET /vehicle-telemetry/last-seen` and `GET /vehicle-telemetry/zone-entry-counts` every 2 seconds via React Query. WebSockets would give lower latency but add infrastructure (a pub/sub layer, connection-state management, reconnection logic, broadcast fanout). For a 2-second refresh target on a small fleet, polling is dramatically simpler, stateless, cache-friendly, and works the same way under any deployment topology.

### 3. SOLID + KISS layered OOP on the backend

The backend is intentionally organized in clear layers — **routers → handlers → unit-of-work → repositories → models** — with one handler per use case, generic `BaseHandler`/`BaseRepository` base classes, and DTOs (`BaseDataTransfer`) at every boundary. This keeps each piece independently testable, makes adding a new endpoint mechanical, and avoids the maintenance cost of clever abstractions. OOP fits the domain because each use case has clear collaborators (session, repos, DTOs) that benefit from a stable contract.

## Assumptions where the spec was open

- **"Anomaly" is intentionally simplified** to *"a vehicle hasn't reported in for more than N seconds."* No ML, no error-code heuristics, no compound rules — just freshness against the configured threshold.
- **A real fleet doesn't exist**, so I built a small Node + axios + faker simulator that emits ~50 req/s across 50 fixed vehicles (`vehicle_1`..`vehicle_50`). To exercise the anomaly path, the simulator randomly silences 10–15% of the vehicles for 60 seconds at a time. This gives the dashboards realistic, live data to render.
- **Zone semantics**: I treat `zone_entered` as an enum of warehouse zones; "entering a zone" = a contiguous run of telemetry rows for the same vehicle with the same zone.

## What would need to change at significant scale

By "significant" I mean an order-of-magnitude jump in vehicles, events/sec, or concurrent dashboard viewers.

- **Decouple ingestion from persistence.** A burst of events that exceeds Postgres' write capacity should land in a queue or streaming layer (e.g. Kafka, Redpanda, or even Redis Streams) first. Consumers then drain into the database asynchronously, smoothing spikes and absorbing backpressure.
- **Cache dashboard projections.** The `/last-seen` and `/zone-entry-counts` queries do not need to re-run against the DB on every poll for every viewer. An in-memory cache (e.g. Redis with a 1–2s TTL, or even an in-process cache) collapses N viewers into one DB query per refresh window.
- **Swap Postgres for a time-series store.** Migrating to **TimescaleDB** (a Postgres extension, so minimal code change) would yield faster ingestion via hypertables and purpose-built time-bucket / window aggregations for these exact queries. If the workload outgrows that, a dedicated TSDB (InfluxDB, ClickHouse) becomes worth the cost.

## What I deliberately left out

- **No "current vehicle state" table or \****`UPDATE`**\*\* path.** I do not maintain a denormalized snapshot per vehicle. Everything the dashboards need is derived from the event log via aggregation. This keeps the write path simple, eliminates a class of consistency bugs (snapshot drifting from history), and lets me add new derived views without touching ingestion. The trade-off is that dashboard queries do more work — addressed by caching or a time-series engine when scale demands it.
