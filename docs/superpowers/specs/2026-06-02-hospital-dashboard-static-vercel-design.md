# Hospital Dashboard Static Vercel Design

## Goal

Create a standalone public GitHub-ready project named `Hospital Dashboard`.
The project is a demonstration copy derived from the existing visualization
project. It keeps the existing seven dashboard modules, month filtering, and
department filtering, while removing the login flow and the runtime Flask API
from the copy only. The deployed site must work as a static Vue/Vite
application on Vercel.

## Source Project Preservation

The existing workspace project remains unchanged. Its original `frontend/`,
`backend/`, SQLite warehouse, raw data, login page, authentication store, Flask
authentication module, and local development workflow stay in place.

Implementation work happens only inside the new sibling directory:

```text
New project/
  frontend/                 original frontend, unchanged
  backend/                  original backend, unchanged
  fy_hospital_dw.db         original local warehouse, unchanged
  Hospital Dashboard/       copied and simplified public demonstration version
```

The new repository copies the reusable frontend files from the original
project, then removes login-specific files and replaces runtime API access with
static snapshot access inside the copy.

## Scope

The new project includes:

- The existing Vue dashboard interface and seven visualization modules.
- Static JSON snapshots generated from the local SQLite warehouse.
- A local Python export script for refreshing snapshots after data changes.
- GitHub and Vercel deployment documentation.
- SPA route fallback configuration for direct navigation.

The new demonstration repository excludes:

- Login page, authentication store, route guards, session handling, user badge,
  role label, and logout button.
- Flask runtime deployment and backend authentication code.
- The SQLite database, raw source data, Python cache files, `node_modules`, and
  build output.

## Architecture

The deployed application is a Vite-built Vue single-page application. It reads
versioned static JSON files from `public/data/` through a small data client.

The local export workflow runs a Python script:

```text
local SQLite warehouse
  -> existing Python service calculations
  -> scripts/export_static_data.py
  -> public/data/**/*.json
  -> Vue/Vite build
  -> GitHub
  -> Vercel static hosting
```

The original SQLite warehouse is an export input only. It stays in the source
workspace and is never copied into the new repository.

## Static Snapshot Layout

The snapshot layout mirrors the existing API behavior:

```text
public/data/
  manifest.json
  filters.json
  refresh-info.json
  summary/<month>.json
  modules/hospital-overview/<month>.json
  modules/dept-performance/<month>/all.json
  modules/dept-performance/<month>/<department-key>.json
  modules/patient-flow/<month>.json
  modules/quality-alert/<month>.json
  modules/inventory/<month>.json
  modules/finance/<month>.json
  modules/governance-overview/<month>.json
```

`manifest.json` records the snapshot generation time and available files.
`filters.json` includes a `departmentKeys` map from each displayed department
name to a stable ASCII key derived by the exporter. The data client uses that
map when loading department snapshots, avoiding platform-dependent handling of
Chinese file names. The JSON payloads keep the current service-layer response
shapes so the visualization components do not need to be rewritten.

## Frontend Changes

The application opens directly at `/overview`.

The new frontend:

- Removes `/login` and all authentication route handling.
- Removes the authentication store and unauthorized event handling.
- Removes credential-bearing fetch options.
- Replaces API URL construction with static snapshot path resolution.
- Removes the user avatar, role label, and logout action from the top bar.
- Preserves the existing dashboard store, module views, chart behavior,
  exports, month selection, and department selection.

The data client exposes the same high-level request interface used by the
dashboard store. It maps existing logical paths such as `/summary` and
`/modules/finance` to files under `/data/`.

## Export Script

`scripts/export_static_data.py` is run locally from the new repository. By
default it reads the parent workspace database:

```powershell
python scripts/export_static_data.py `
  --db "..\fy_hospital_dw.db" `
  --raw-data-dir "..\FY_Hospital_Raw_Data"
```

The script reuses a copied authentication-free service layer, iterates through
all available months and departments, writes UTF-8 JSON, and fails with a
non-zero exit code when an expected snapshot cannot be generated. Governance
snapshot generation reads the local raw-data governance reports from the
explicit `--raw-data-dir` path.

The generated snapshots are committed to GitHub so Vercel does not require
Python, SQLite, or a backend server.

## Public Repository Safety

The `.gitignore` excludes:

- `*.db`, `*.sqlite`, and `*.sqlite3`
- `FY_Hospital_Raw_Data/`
- `node_modules/`
- `dist/`
- Python cache and virtual environment directories
- local environment files

The committed static snapshots contain only the generated simulated
demonstration data required by the charts.

## Error Handling

If a snapshot cannot be loaded, the frontend displays the existing dashboard
error panel with a static-data loading message. Missing month or department
files are treated as visible loading failures instead of silently falling back
to unrelated data.

If the export script cannot find the database or governance reports, it prints
the missing path and exits without reporting success.

## Verification

Before delivery:

1. Run the snapshot export script against the current local warehouse.
2. Search the new source tree to confirm that login, logout, auth, session, and
   Flask runtime references have been removed from the deployable application.
3. Run `npm run build`.
4. Serve the built static application locally.
5. Verify `/overview`, all seven modules, month selection, and department
   selection in a browser.
6. Confirm the new Git repository does not track the database, raw data,
   `node_modules`, or build output.

## Deployment

The repository root is the Vite project root. Vercel uses:

- Build command: `npm run build`
- Output directory: `dist`
- Framework preset: Vite

`vercel.json` rewrites non-file routes to `/index.html` so direct visits to
dashboard routes work correctly.
