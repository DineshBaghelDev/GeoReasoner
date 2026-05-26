# GeoReasoner — GIS LLM App (MVP)

A lightweight prototype that combines LLM-based planning with deterministic geospatial workflows to demonstrate geospatial reasoning (e.g., flood-prone area analysis). This repository contains a Flask backend that plans and executes workflows and a React + Vite frontend for interactive exploration.

Important: this is a demo/prototype for research and demonstration purposes. It is not validated for operational or safety-critical use.

**Quick overview**
- **Backend**: Flask app in `backend/` exposing a health endpoint and an analysis API.
- **Frontend**: React + TypeScript app in `frontend/` (Vite) that submits natural-language queries and visualizes results on a Leaflet map.
- **Geospatial helpers**: Implementations live in `backend/geospatial_functions.py` and are referenced by `backend/Datastore/function_registry.json`.

**Requirements**
- Python 3.10+ (project was developed on Python 3.12)
- Node.js + npm
- System packages required by some geospatial libs (GDAL/proj) — see `backend/requirements.txt` for Python deps.

**Backend — Setup & Run (Windows PowerShell)**

```powershell
# create and activate virtualenv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# install Python dependencies
pip install -r backend/requirements.txt

# optional: copy/edit environment file
# See backend/.env.example for configuration keys (LLM URL, demo flags)

# run the backend
cd backend
python app.py
```

The backend will start on http://127.0.0.1:5000 by default. Health check: `GET /` returns a simple JSON message.

**Frontend — Setup & Run**

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs at http://localhost:5173 by default. Open the URL in your browser and use the prompt on the home page to run an analysis.

**Quick API test**
You can test the analysis endpoint directly (example using PowerShell):

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/analysis -ContentType 'application/json' -Body '{"query":"Show flood-prone areas in Kerala based on rainfall and elevation"}'
```

Or using curl (bash):

```bash
curl -X POST http://127.0.0.1:5000/analysis \
  -H "Content-Type: application/json" \
  -d '{"query":"Show flood-prone areas in Kerala based on rainfall and elevation"}'
```

**Behavior notes / Caveats**
- If a local LLM service configured in `backend/config.py` is not reachable, the app falls back to deterministic example workflows and will show a demo banner in the UI.
- The project is a research/demo prototype. Results should not be used as authoritative geospatial or safety-critical outputs without further validation and domain-specific testing.

**Key files and where to look**
- `backend/app.py` — Flask entrypoints and API handlers.
- `backend/agent.py` — planning logic (LLM-first with deterministic fallback) and solution packaging.
- `backend/geospatial_functions.py` — concrete geospatial helper implementations used by workflows.
- `backend/Datastore/function_registry.json` — registry of available function metadata.
- `frontend/src/pages/Analysis/AnalysisPage.tsx` — component that fetches and renders analysis results.
- `frontend/src/customComponents/Map/Map.tsx` — Leaflet map component used for previews.

**Building for production (optional)**

```bash
# build frontend
cd frontend
npm run build

```

