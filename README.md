# Vehicle Telemetry Platform

A full-stack vehicle telemetry pipeline: a TypeScript **simulator** emits readings into a Python **backend**, which persists them to **PostgreSQL**. A React **frontend** visualizes anomalies and zone-entry counts, and **pgAdmin** is included for ad-hoc DB inspection.

## Architecture

```mermaid
flowchart LR
    sim[Simulator<br/>Node + TS<br/>axios + faker]
    fe[Frontend<br/>React + Vite<br/>Tailwind + React Query]
    be[Backend<br/>FastAPI + SQLModel<br/>async psycopg]
    db[(PostgreSQL 16)]
    pg[pgAdmin]

    sim -->|POST /vehicle-telemetry<br/>50 req/s| be
    fe  -->|GET /vehicle-telemetry/last-seen<br/>GET /vehicle-telemetry/zone-entry-counts<br/>poll every 2s| be
    be  -->|async SQL| db
    pg  -.->|inspect| db
```

All services run as containers orchestrated by `docker-compose.yml` at the repo root.

## Components

| Service | Path | Port | Purpose |
| --- | --- | --- | --- |
| **db** | (image: `postgres:16`) | 5432 | Primary datastore. Has a `pg_isready` healthcheck — all dependent services wait on it. |
| **migrations** | `backend/` (target: `migration`) | — | Runs `alembic upgrade head` once on startup, then exits. |
| **backend** | `backend/` (target: `dev`) | 8000 | FastAPI app exposing the telemetry API. Uvicorn with hot-reload. Healthchecked via `GET /healthcheck`. |
| **frontend** | `frontend/` | 5173 | Vite dev server with HMR. Consumes the backend directly at `http://localhost:8000`. |
| **simulator** | `simulator/` | — | TS/Node service that emits 50 telemetry posts/sec across 50 fixed vehicles. Started on-demand via a profile. |
| **pgadmin** | (image: `dpage/pgadmin4`) | 8080 | Pre-wired pgAdmin instance with the local Postgres server already registered. |

## Folder layout

```
.
├── docker-compose.yml         # orchestrates all 6 services
├── Makefile                   # dev workflow targets
├── .env                       # credentials and connection strings
├── backend/                   # Python FastAPI + SQLModel — see .claude/skills/backend-structure
├── frontend/                  # React + Vite + Tailwind — see .claude/skills/frontend-structure
├── simulator/                 # TS simulator hitting the backend at 50 req/s
├── pgadmin/                   # pgAdmin config: pgpass + servers.json
└── .claude/
    └── skills/                # SKILL.md files: backend-structure, frontend-structure, auto-migrate
```

## Domain

The data model centers on **vehicle telemetry**: each reading carries a `vehicle_id`, position, battery, speed, status (`moving|idle|charging|offline|error`), optional `zone_entered` (warehouse zone enum), and any active error codes.

The backend exposes:

- `POST /vehicle-telemetry` — ingest a single reading.
- `GET /vehicle-telemetry/last-seen` — per-vehicle seconds since most recent report. Used by the anomaly dashboard to flag offline vehicles.
- `GET /vehicle-telemetry/zone-entry-counts` — counts of distinct zone visits across all vehicles (via window functions + CTEs). Used by the zone dashboard.

The simulator continuously feeds the system; 10–15% of its 50 vehicles are randomly silenced for 1 minute at a time, which the anomaly dashboard surfaces in real time.

## Prerequisites

- **Docker** (with the Compose plugin, i.e. `docker compose ...`).
- **Make** — the included `Makefile` is the entry point for every workflow command below.

No local Python, Node, or PostgreSQL install is required — everything runs in containers.

## Running the application

Spin up the full stack (db, migrations, backend, frontend, pgAdmin) and start the telemetry simulator with a single command:

```sh
make start-demo
```

This is equivalent to `make up` followed by `make simulator-start`.

Once all services report healthy, open the dashboard in your browser:

➡ **http://localhost:5173/**

You should see the **Vehicle Telemetry Dashboard** with the anomaly grid (green/red dots per vehicle) and the zone-entry counts table. Both panels poll the backend every 2 seconds, so data appears within a few seconds of the simulator starting.

## Make targets

```sh
make up              # start db, migrations, backend, frontend, pgadmin
make simulator-start # start the simulator (profile-gated)
make dev             # both of the above

make logs            # tail all service logs
make down            # tear down + drop the DB volume

make integration-test           # run pytest inside the backend container
make add-migration name="..."   # autogenerate an Alembic migration
make psql                       # psql shell in the postgres container
make simulator-stop             # stop the simulator without touching other services
```

### Endpoints

- **Frontend dashboard**: http://localhost:5173
- **Backend API**: http://localhost:8000 (Swagger at `/docs`)
- **pgAdmin**: http://localhost:8080 (credentials in `.env`)

## Further reading

- `backend/` layout, layers, and conventions → `.claude/skills/backend-structure/SKILL.md`
- `frontend/` layout, feature folders, hooks → `.claude/skills/frontend-structure/SKILL.md`
- Auto-migration hook behavior → `.claude/skills/auto-migrate/SKILL.md`
