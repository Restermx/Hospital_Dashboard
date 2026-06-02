# Hospital Dashboard Static Vercel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a copied, login-free public demonstration version of the hospital dashboard that runs as a static Vue/Vite site on Vercel while preserving the original workspace project unchanged.

**Architecture:** Copy the reusable Vue frontend into the standalone `Hospital Dashboard` repository. Replace runtime Flask requests with static JSON snapshot resolution under `public/data/`. Generate those snapshots locally from the original SQLite warehouse with a Python exporter that reuses a copied, authentication-free service layer.

**Tech Stack:** Vue 3, Vue Router, Pinia, ECharts, Vite, Python 3, SQLite, Node.js built-in test runner

---

## File Structure

```text
Hospital Dashboard/
  src/                         copied Vue application without auth files
  public/data/                 committed generated dashboard snapshots
  scripts/export_static_data.py
  scripts/static_database.py
  scripts/static_service.py
  tests/staticDataClient.test.js
  tests/test_export_static_data.py
  package.json
  package-lock.json
  vite.config.js
  index.html
  README.md
  .gitignore
  vercel.json
```

`src/utils/staticDataClient.js` owns static path resolution and JSON loading.
`scripts/static_database.py` owns configurable SQLite access.
`scripts/static_service.py` is the copied service calculation layer with a
configurable governance-report directory.
`scripts/export_static_data.py` owns snapshot iteration and file writing.

### Task 1: Copy The Frontend Demonstration Base

**Files:**
- Copy: `../frontend/index.html`
- Copy: `../frontend/package.json`
- Copy: `../frontend/package-lock.json`
- Copy: `../frontend/vite.config.js`
- Copy: `../frontend/src/**`
- Exclude: `src/views/LoginView.vue`
- Exclude: `src/stores/auth.js`

- [ ] **Step 1: Copy reusable frontend files into the standalone repository**

Run:

```powershell
Copy-Item ..\frontend\index.html, ..\frontend\package.json, ..\frontend\package-lock.json, ..\frontend\vite.config.js .
Copy-Item ..\frontend\src . -Recurse
Remove-Item src\views\LoginView.vue, src\stores\auth.js
```

- [ ] **Step 2: Confirm the source project remains unchanged**

Run:

```powershell
Get-Item ..\frontend\src\views\LoginView.vue, ..\frontend\src\stores\auth.js
```

Expected: both original files still exist.

### Task 2: Add Static Data Path Tests

**Files:**
- Create: `tests/staticDataClient.test.js`
- Create: `src/utils/staticDataClient.js`
- Modify: `src/stores/dashboard.js`

- [ ] **Step 1: Write failing path-resolution tests**

```js
import test from 'node:test'
import assert from 'node:assert/strict'

import { resolveStaticDataPath } from '../src/utils/staticDataClient.js'

test('resolves filters and summary snapshots', () => {
  assert.equal(resolveStaticDataPath('/meta/filters'), '/data/filters.json')
  assert.equal(resolveStaticDataPath('/summary', { month: '2025-03' }), '/data/summary/2025-03.json')
})

test('resolves module snapshots and ASCII department keys', () => {
  const context = { departmentKeys: { '内科': 'dept-001' } }
  assert.equal(
    resolveStaticDataPath('/modules/finance', { month: '2025-03' }, context),
    '/data/modules/finance/2025-03.json'
  )
  assert.equal(
    resolveStaticDataPath('/modules/dept-performance', { month: '2025-03', department: '内科' }, context),
    '/data/modules/dept-performance/2025-03/dept-001.json'
  )
})
```

- [ ] **Step 2: Run tests and observe the missing-module failure**

Run: `node --test tests/staticDataClient.test.js`

Expected: FAIL because `src/utils/staticDataClient.js` does not exist.

- [ ] **Step 3: Implement static data resolution and loading**

Create `src/utils/staticDataClient.js` with explicit mappings for filters,
refresh info, summary, seven modules, and department keys. Update the dashboard
store to load filters first and pass `departmentKeys` into module requests.

- [ ] **Step 4: Run tests**

Run: `node --test tests/staticDataClient.test.js`

Expected: PASS.

### Task 3: Remove Login UI From The Copied Frontend

**Files:**
- Modify: `src/main.js`
- Modify: `src/router/index.js`
- Modify: `src/layouts/AppShell.vue`
- Modify: `src/styles.css`
- Delete: `src/utils/apiClient.js`

- [ ] **Step 1: Remove authentication imports, events, route guards, login route, user badge, and logout action**

The copied application must open `/overview` directly and contain no runtime
authentication behavior.

- [ ] **Step 2: Search the copied deployable source**

Run:

```powershell
rg -n "LoginView|useAuthStore|auth:unauthorized|logout|credentials|/auth/" src
```

Expected: no matches.

### Task 4: Add Snapshot Export Tests

**Files:**
- Create: `tests/test_export_static_data.py`
- Create: `scripts/static_database.py`
- Copy and modify: `scripts/static_service.py`
- Create: `scripts/export_static_data.py`

- [ ] **Step 1: Write failing exporter helper tests**

```python
from scripts.export_static_data import department_key, snapshot_relative_path


def test_department_key_is_stable_ascii():
    assert department_key("内科", 1) == "dept-001"


def test_department_snapshot_path_uses_ascii_key():
    assert snapshot_relative_path("dept-performance", "2025-03", "dept-001") == (
        "modules/dept-performance/2025-03/dept-001.json"
    )
```

- [ ] **Step 2: Run tests and observe the missing-module failure**

Run: `python -m unittest discover -s tests -p "test_*.py" -v`

Expected: FAIL because `scripts/export_static_data.py` does not exist.

- [ ] **Step 3: Add configurable database and service copies**

Copy the original service calculation layer to `scripts/static_service.py`.
Change its database import to `scripts.static_database` and make the governance
report directory configurable through `set_raw_data_dir(path)`.

- [ ] **Step 4: Implement exporter**

The exporter parses `--db`, `--raw-data-dir`, and `--output`; validates inputs;
sets paths; iterates all months and departments; writes UTF-8 JSON; and records
the generated files in `manifest.json`.

- [ ] **Step 5: Run exporter tests**

Run: `python -m unittest discover -s tests -p "test_*.py" -v`

Expected: PASS.

### Task 5: Generate Static Snapshots

**Files:**
- Create: `public/data/**/*.json`

- [ ] **Step 1: Export current simulated data**

Run:

```powershell
python scripts\export_static_data.py --db "..\fy_hospital_dw.db" --raw-data-dir "..\FY_Hospital_Raw_Data"
```

Expected: exit code `0` and a generated-file count.

- [ ] **Step 2: Validate snapshot layout**

Run:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected: PASS, including generated snapshot existence checks.

### Task 6: Add GitHub And Vercel Files

**Files:**
- Create: `.gitignore`
- Create: `vercel.json`
- Create: `README.md`
- Modify: `package.json`

- [ ] **Step 1: Add public-repository exclusions**

Exclude databases, raw data, dependencies, build output, Python cache,
virtual environments, environment files, and local logs.

- [ ] **Step 2: Add Vercel SPA rewrite**

```json
{
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
}
```

- [ ] **Step 3: Add deployment and snapshot-refresh documentation**

Document local preview, `npm run build`, Vercel import settings, excluded local
inputs, and the export command.

### Task 7: Verify The Demonstration Repository

**Files:**
- Verify: entire repository

- [ ] **Step 1: Run automated tests**

Run:

```powershell
npm test
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected: PASS.

- [ ] **Step 2: Build static frontend**

Run: `npm run build`

Expected: Vite build exits `0`.

- [ ] **Step 3: Serve build and verify in browser**

Run: `npm run preview -- --host 127.0.0.1`

Verify `/overview`, all seven module routes, a month change, and a department
selection in the in-app browser.

- [ ] **Step 4: Audit public repository contents**

Run:

```powershell
git status --short
git check-ignore -v -- ..\fy_hospital_dw.db
rg -n "LoginView|useAuthStore|auth:unauthorized|logout|credentials|/auth/|Flask|session" src scripts README.md
```

Expected: source-project database remains outside the repository; no deployable
authentication references exist; `public/data/` is tracked content.

- [ ] **Step 5: Commit verified demonstration version**

```powershell
git add .
git commit -m "feat: add static login-free dashboard demo"
```
