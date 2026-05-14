---
name: frontend-structure
description: Reference for the React + Vite + TypeScript frontend layout in `frontend/`. Use whenever adding/modifying components, API calls, React Query hooks, Tailwind styles, or wiring the app shell — covers the feature-folder layout (component → api/ → hooks/), the shared HTTP client, React Query polling conventions, Tailwind v4 setup, and the Docker/dev workflow.
---
# Frontend Structure

The frontend lives in `frontend/` and is a React SPA built with Vite. It follows a feature-folder layout where each top-level UI feature owns its API calls, hooks, and components. State/server-cache is React Query; styling is Tailwind v4; HTTP is a thin typed wrapper around axios.

## Tech stack

- **Runtime**: Node 22 (Alpine in Docker)
- **Build**: Vite, TypeScript (`verbatimModuleSyntax` enabled — types must be imported with `import type` / `type` modifier)
- **UI**: React 19 + React DOM
- **Server state**: `@tanstack/react-query` (v5)
- **HTTP**: `axios`
- **Styling**: Tailwind CSS v4 via `@tailwindcss/vite` plugin (no `tailwind.config.js`; uses `@import "tailwindcss"` in `index.css`)

## Directory layout

```
frontend/
├── Dockerfile                  # node:22-alpine, runs `npm run dev`
├── .dockerignore               # node_modules, dist
├── package.json                # dev/build/preview scripts
├── vite.config.ts              # plugins: react(), tailwindcss(); server.host=true, port=5173
├── tsconfig*.json
├── index.html                  # Vite entry
└── src/
    ├── main.tsx                # createRoot + QueryClientProvider + <App />
    ├── App.tsx                 # top-level layout that composes feature components
    ├── index.css               # @import "tailwindcss";
    ├── shared/
    │   └── httpClient.ts       # axios instance + typed get<T>/post<T,B> helpers
    └── components/
        └── <FeatureName>/      # one folder per UI feature (PascalCase)
            ├── index.tsx       # the feature component (named export)
            ├── api/
            │   └── get<Thing>.ts   # one file per endpoint, typed
            └── hooks/
                └── use<Thing>.ts   # one React Query hook per endpoint
```

## Layered conventions

```
React component (components/<Feature>/index.tsx)
  → React Query hook (components/<Feature>/hooks/use<Thing>.ts)
  → API call         (components/<Feature>/api/get<Thing>.ts)
  → shared/httpClient.ts → axios → backend
```

Keep components dumb about HTTP. Components only consume hooks. Hooks only consume API functions. API functions only consume `shared/httpClient`. This makes each layer independently testable and replaceable.

## Core conventions

### Shared HTTP client — `src/shared/httpClient.ts`
- Exports an axios instance pointed at `http://localhost:8000` (local dev only — no proxy, no SSR).
- Exports generic `get<T>(url)` and `post<T, B>(url, body)` helpers that return `Promise<T>`.
- All API calls in feature folders MUST go through these helpers.

### API functions — `components/<Feature>/api/<verb><Thing>.ts`
- Define a TypeScript `interface` for the response shape using **camelCase** (matches the backend's `BaseDataTransfer` alias generator).
- Export the function as a named export: `export function getX(): Promise<X[]> { return get<X[]>("/path") }`.
- One file per endpoint. Path is hardcoded; no base URL — `httpClient` owns that.

### Hooks — `components/<Feature>/hooks/use<Thing>.ts`
- Wrap the API function in `useQuery`.
- `queryKey` is a string array unique to the endpoint (e.g. `["vehicles-last-seen"]`).
- For live dashboards, use `refetchInterval: 2000` (or appropriate ms) to poll.
- Import the response type as `import { fn, type Response } from "../api/..."` — `verbatimModuleSyntax` requires the `type` modifier on types-only imports, otherwise Vite throws `does not provide an export named ...` at runtime.

### Components — `components/<Feature>/index.tsx`
- Default to a named export matching the folder (`export function FeatureName() {...}`).
- Consume hook(s), handle `isLoading` / `isError`, render with Tailwind utility classes.
- No fetching logic, no axios imports — those belong in `api/`.

### Styling — Tailwind v4
- All styling via utility classes on JSX. No CSS modules, no styled-components.
- Global styles only in `index.css` (currently just `@import "tailwindcss";`).
- Dark theme convention used in current app: `bg-gray-950` page bg, `bg-gray-900` / `bg-gray-800` panels, `text-gray-100` body, `text-gray-400` muted.

### App shell — `App.tsx`
- Composes feature components into a single page.
- Centered container pattern: `mx-auto max-w-5xl px-6 py-10 flex flex-col gap-10`.

### Entry — `main.tsx`
- Wraps `<App />` in `<StrictMode>` and `<QueryClientProvider client={queryClient}>`.
- A single `QueryClient` is created at module scope.

## Adding a new feature — checklist

1. **Folder**: `mkdir frontend/src/components/<FeatureName>/{api,hooks}`.
2. **API**: `components/<FeatureName>/api/<verb><Thing>.ts` — define the response `interface`, export a function calling `get<T>`/`post<T,B>`.
3. **Hook**: `components/<FeatureName>/hooks/use<Thing>.ts` — `useQuery` with a unique `queryKey` and `refetchInterval` if live.
4. **Component**: `components/<FeatureName>/index.tsx` — consume the hook, render with Tailwind.
5. **Mount**: import and render the component in `App.tsx` (or a route).

## Running and operating

- **Local dev (host)**: `cd frontend && npm install && npm run dev` — Vite at `http://localhost:5173`, hits backend at `http://localhost:8000` directly (no proxy).
- **Docker**: `docker compose up -d frontend` — same dev server, container has source volume-mounted for HMR. Backend must be healthy first (`depends_on: backend: condition: service_healthy`).
- **Build**: `npm run build` — `tsc -b && vite build` outputs to `dist/`.

## Common pitfalls

- **`does not provide an export named X`** at runtime → you imported a type without `type` (`import { Foo }` where `Foo` is an interface). Vite strips type-only re-exports under `verbatimModuleSyntax`. Use `import { fn, type Foo }`.
- **CORS errors hitting backend** → backend `bootstrap.py` must allow the frontend origin (`http://localhost:5173`). Update the CORS middleware allowlist if Vite's port changes.
- **Tailwind classes not applying** → `index.css` must contain `@import "tailwindcss";` and the `@tailwindcss/vite` plugin must be active in `vite.config.ts`. No `tailwind.config.js` is needed in v4 unless you customize.
- **Polling never refreshes** → `useQuery` requires `refetchInterval` in milliseconds, and the query must not be `enabled: false`.
- **camelCase mismatch** → backend uses `BaseDataTransfer` with `alias_generator=to_camel`, so JSON is camelCase. Frontend interfaces MUST use camelCase keys verbatim.

## Code Style

- **Naming**: PascalCase for components and folders, camelCase for functions/hooks/variables.
- **Files**: One responsibility per file (one component, one hook, one API call).
- **Types**: Always type API responses with an explicit `interface`. Never use `any`. Prefer `unknown` at boundaries.
- **Imports**: Group: React/3rd-party first, then local (relative). Use `import type` for type-only imports.
