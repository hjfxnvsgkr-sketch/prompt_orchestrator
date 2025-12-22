# Prompt Orchestrator

Task queue + control panel for GPU/CPU render jobs. Provides a Windows-first FastAPI service, Typer CLI, Tkinter GUI, and JSON-backed manifests so terminals can coordinate work without touching shared files.

## Windows-first layout
- `src/prompt_orchestrator/`: pipeline (`pipeline.py`), presets loader (`presets.py`), job queue + watch-folder (`jobs.py`), FastAPI server (`server.py`), Typer CLI (`cli.py`), exporters (`exporters.py`).
- `data/presets/`: YAML presets (visual/audio/game).
- `samples/`: demo prompts + manifest examples.
- `scripts/run_server.bat`, `scripts/run_cli.bat`: Windows helpers (set `PYTHONPATH` and start).
- `gui/simple_gui.py`: optional Tkinter front-end that queues + processes prompts locally.

## Processing modes

- `PO_PROCESS_MODE=pipeline` (default): FastAPI processes jobs inline (stub/demo flow).
- `PO_PROCESS_MODE=worker`: jobs stay queued until `jobs_worker.py` claims and completes them. Use this for the macOS desktop app + real providers; Worker Control sets this automatically when launching the worker.

## Quick start (Windows-friendly)

```powershell
cd tools\prompt_orchestrator
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
set PYTHONPATH=%CD%\src
python -m prompt_orchestrator.server  # FastAPI at http://localhost:8070/health
```

CLI examples:

```powershell
set PYTHONPATH=%CD%\src
python -m prompt_orchestrator.cli send "High-res sprite sheet for farm animals"
python -m prompt_orchestrator.cli list-presets
python -m prompt_orchestrator.cli watch-folder samples\input --iterations 2
```

Keep outputs contained by pointing the Typer CLI at custom paths: `--state-path`, `--output-root`, `--manifest-dir`, and `--log-path`. Export collected manifests anytime:

```powershell
python -m prompt_orchestrator.cli export-manifest --dest .\manifests_export
```

GUI:

```powershell
set PYTHONPATH=%CD%\src
python gui\simple_gui.py
```

Packaging (Windows, PyInstaller onefile):

```powershell
set PYTHONPATH=%CD%\src
pyinstaller --clean --noconfirm --onefile --name PromptOrchestrator `
  --add-data "data;data" --add-data "samples;samples" src/prompt_orchestrator/server.py
```
Use `desktop/package_windows.ps1` for signed builds on a Windows runner; artifacts land under `desktop/dist/windows/`.

Health check (FastAPI): <http://localhost:8070/health>

### Submit a prompt

Windows Typer CLI (local queue + manifest):

```powershell
set PYTHONPATH=%CD%\src
python -m prompt_orchestrator.cli send "Wide 3D render of the Barn..."
```

Legacy client CLI (targets the API; keep using it for macOS/Linux flows):

```bash
python3 tools/prompt_orchestrator/client_cli.py \
  --submitter "Terminal A" \
  --target-dir "Assets/Farm/structures/exterior" \
  "Wide 3D render of the Barn..."
```

`POST /jobs` now accepts a single prompt object, a raw string, an array of prompts, or a newline-separated prompt string. Each prompt runs through a lightweight classifier (visual keywords: `image`, `sprite`, `texture`; audio keywords: `sound`, `audio`, `sfx`) and sets `modality` + `route` (`image_orchestrator`, `audio_processing`, or the `default` queue for `auto`).

```bash
curl -X POST http://localhost:8070/jobs \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Upscale this texture map for the castle walls"}'
```

```bash
curl -X POST http://localhost:8070/jobs \
  -H "Content-Type: application/json" \
  -d '["Sprite for the hero", "Looping audio sfx for rain"]'
```

```bash
curl -X POST http://localhost:8070/jobs \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Forest texture pack\nAmbient sound design with wind sfx"}'
```

Responses include `job_ids` when multiple jobs are created. Provide `modality` explicitly in the payload to override the heuristic if needed. You can also upload JSON/JSONL for batch submission:

```bash
python3 tools/prompt_orchestrator/client_cli.py \
  --submitter "Terminal A" \
  --upload-jsonl path/to/prompts.jsonl
```

Uploaded entries and JSONL lines are passed through the same classifier, and multi-line prompt strings will be split into individual jobs.

### Web kiosk

Open `tools/prompt_orchestrator/kiosk/index.html` in a browser to:

- Submit a single prompt,
- Upload JSON/JSONL via `POST /jobs/upload`,
- View a filtered job list by status/modality (refreshes every 15s).

Use the Settings panel to save your API URL and default submitter.

### Desktop app (macOS)

To build a local double-clickable app:

```bash
cd tools/prompt_orchestrator
./build_app.sh
```

The script builds a venv, packages `desktop/dist/PromptOrchestrator.app` with PyInstaller, and launches the FastAPI server in the background with the kiosk UI in a native window. Drag it into Applications and right-click → Open the first time if Gatekeeper warns.

### Claim (manual worker loop)

```bash
python3 tools/prompt_orchestrator/worker_cli.py --worker-id gpu-terminal --modalities visual
```

The worker CLI currently prints the job and marks it as failed (placeholder). Replace that section with your actual render pipeline.

### Jobs worker (macOS/Linux, sequential dispatch)

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux: source .venv/bin/activate
pip install -r requirements.txt

# Environment variables (examples; set your real keys)
export IMAGE_API_KEY=<YOUR_IMAGE_API_KEY>
export IMAGE_AI_ENDPOINT="https://api.your-image-provider.example/v1/generate"
export AUDIO_API_KEY=<YOUR_AUDIO_API_KEY>
export AUDIO_API_ENDPOINT="https://api.your-tts.example/v1/speech"
export DEFAULT_AI_KEY=<OPTIONAL_FALLBACK_KEY>
export DEFAULT_AI_ENDPOINT="https://api.your-fallback.example/v1/generate"

python3 tools/prompt_orchestrator/jobs_worker.py \
  --host http://localhost:8070 \
  --worker-id mac-image-worker \
  --modalities visual \
  --routes image_orchestrator \
  --post-delay 1.0
```

Use `--dry-run` to exercise the queue without hitting external APIs. Jobs route via the `route` field:

- `image_orchestrator` → `send_to_image_ai` (IMAGE_API_KEY, IMAGE_AI_ENDPOINT)
- `audio_processing` → `send_to_audio_ai` (AUDIO_API_KEY, AUDIO_API_ENDPOINT)
- Unknown/`default` → `send_to_default_ai` (DEFAULT_AI_KEY, DEFAULT_AI_ENDPOINT)

`scripts/test_worker.py` runs a small dry-run (server must be running):

```bash
PO_HOST=http://localhost:8060 python3 tools/prompt_orchestrator/scripts/test_worker.py
```

Send a list of prompts in order:

```bash
cat > /tmp/prompts.json <<'EOF'
["Prompt 1 ...", "Prompt 2 ...", "..."]
EOF
curl -X POST http://localhost:8060/jobs \
  -H "Content-Type: application/json" \
  -d @/tmp/prompts.json
```

The worker is single-threaded so prompts are dispatched in the order they are claimed.

### Desktop app worker controls

Inside the macOS `.app` (pywebview):
- Set your API URL in the top right and save it.
- In “Worker Control” paste your image provider API key + endpoint and your audio/text-to-speech provider API key + endpoint, then click “Save & Start Worker.” This launches `jobs_worker.py` with those env vars and routes visual/audio jobs to the chosen services. If the image key or endpoint is missing, the app falls back to local stub previews. Any JSON POST image or TTS API can be used.

**Test Connection (optional)**: The Worker Control panel includes a “Test Connection” button for image and audio providers. It sends a lightweight probe to the configured endpoint to validate reachability and credentials. It does **not** enqueue jobs or submit prompts.

### Classifier self-test

```bash
python3 tools/prompt_orchestrator/scripts/test_classifier.py
```

Runs in-process via the Windows FastAPI app (dependency overrides) and prints the chosen modalities/routes.

## REST API

Windows FastAPI (`src/prompt_orchestrator/server.py`, default `http://localhost:8070`):

- `GET /health`
- `GET /jobs`
- `GET /jobs/{id}`
- `POST /jobs` (string/object/list; background task processes + writes manifest)
- `POST /jobs/{id}/retry`

Legacy macOS/Linux API (`tools.prompt_orchestrator.server`, default `http://localhost:8060`) still exposes:

- `POST /jobs/batch`, `POST /jobs/upload`, `POST /jobs/claim`, `POST /jobs/{id}/complete`, `POST /jobs/{id}/fail`, `POST /jobs/{id}/retry`, `GET /stats`

Windows queue state: `data/queue_state_windows.json`; legacy queue: `queue_state.json`. Manifests for the Windows pipeline are written under `samples/manifests/`.

## Testing

```bash
cd tools/prompt_orchestrator
source .venv/bin/activate  # Windows: .\.venv\Scripts\activate
PYTHONPATH=src python -m pytest tests
```

`tests/test_pipeline.py` validates routing + manifest writing; `tests/test_api.py` hits the FastAPI server via TestClient. Logs land in `logs/pipeline_sample.log`.

## UI status

Static web UI to monitor/assign jobs will land in a later iteration (hooking into the same APIs). For now use the CLI or curl to interact.

## Release 0.1.0 (macOS)
- PyInstaller build now targets Python 3.11 to avoid macOS 26.1 stdlib signature issues (e.g., `unicodedata`).
- Worker bootstrap runs inside the packaged app (no external Python needed); empty API keys fall back to stub outputs instead of exiting.
- MAS packaging uses a simplified sandbox entitlements plist (network + user-selected files), Assets.car is regenerated from `assets/AppIcon1024.png`, and the provisioning profile is embedded.
- StoreKit 2 entitlement refresh is wired for the Studio plan (manual refresh only; core visual/audio remain lifetime).
- Support URL and review/demo notes remain in `docs/app_store_support.md` for App Store submissions.
