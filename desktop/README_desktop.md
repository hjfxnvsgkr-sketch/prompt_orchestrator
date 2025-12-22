# Prompt Orchestrator Desktop Build

This folder contains the pywebview-based launcher and PyInstaller build script.
Current macOS bundle version: 0.1.0 (build 0.1.2). `build_app.sh` now pins Python 3.11 to avoid macOS 26.1 signature issues on stdlib `.so` files.

## Environment

- Shared runtime (desktop, CLI, kiosk): set `PO_BACKEND_URL` (and optional `PO_API_KEY`) plus worker connectors `IMAGE_API_KEY`/`IMAGE_AI_ENDPOINT` and `AUDIO_API_KEY`/`AUDIO_API_ENDPOINT` (optional `DEFAULT_AI_KEY`/`DEFAULT_AI_ENDPOINT`) when you want local jobs to call external providers. `IMAGE_API_ENDPOINT`/`IMAGE_ENDPOINT` and `AUDIO_ENDPOINT` remain supported as aliases. See `docs/config_keys.md` for the full list.
- macOS signing/notarization: export `CODESIGN_IDENTITY` (and optional `CODESIGN_ENTITLEMENTS`) plus `NOTARY_APPLE_ID`, `NOTARY_TEAM_ID`, `NOTARY_APP_SPECIFIC_PW`. Real values live under `~/secure_env/production.env`; the packaging scripts read them from the shell.
- StoreKit helper (Studio entitlements): `build_app.sh` compiles `desktop/storekit_entitlements.swift` via `xcrun swiftc`; ensure Xcode/Command Line Tools are installed.
- Windows signing: `desktop/package_windows.ps1` reads `WINDOWS_CERT_PFX_PATH` + the password env named by `WINDOWS_CERT_PASSWORD_ENV` (e.g., `WINDOWS_CERT_PASSWORD`). Legacy `WINDOWS_PFX_PATH`/`WINDOWS_PFX_PASSWORD` remain a fallback. A template `.env.windows.example` at the repo root carries demo values you can copy to `desktop/dist/windows/PromptOrchestrator/.env` or embed via `-EmbedEnv`.
- Diagnostics (opt-in): set `PO_TELEMETRY_ENABLED=1` to allow `/telemetry` writes, optionally override `PO_TELEMETRY_LOG` (defaults to `~/Downloads/PromptOrchestrator/telemetry.log`). The kiosk toggle only posts non-secret event names/counts when enabled.

## Plans & capabilities (core vs future studio)

- Core plan (current one-time purchase): visual + audio enabled, video + animation locked.
- Studio plan (future): visual + audio + video + animation enabled.
- Dev/test overrides: `PO_PLAN` controls the plan name; `PO_ALLOW_VIDEO=1` and `PO_ALLOW_ANIMATION=1` can temporarily unlock those modalities during development. These envs are not exposed to end users.

## Build steps (macOS)

```bash
cd tools/prompt_orchestrator
./build_app.sh
open desktop/dist/PromptOrchestrator.app   # FastAPI otomatik kalkar, kiosk UI açılır
```

Temiz build:

```bash
rm -rf desktop/.venv desktop/build desktop/dist
./build_app.sh
```

FastAPI dokümantasyonuna bakmak için:

```bash
open http://127.0.0.1:8060/docs
```

Finder double-click senaryosu:

```bash
bash desktop/build_app.command
```

The script creates a virtualenv, installs dependencies, and produces:

```
desktop/dist/PromptOrchestrator.app
```

### Launching

Double-click the `.app`, or run:

```bash
open ~/tools/prompt_orchestrator/desktop/dist/PromptOrchestrator.app
```

The app starts the FastAPI server in the background and opens the kiosk UI inside a desktop window.

### Worker control (kiosk içinden)

- In “Worker Control”:
  - API URL: point to your running backend (set your own host; use `http://localhost:8060` if you are running the bundled backend locally).
  - Modalities: Visual + Audio are enabled by default; Video + Animation are visible but locked in the core plan.
  - Image API Key / Image Endpoint: the credentials and POST endpoint for your chosen image provider. If set, visual prompts will generate real images; otherwise a local stub preview is written.
  - Audio API Key / Audio Endpoint: the credentials and POST endpoint for your chosen text-to-speech provider.
- Use “Test Connection” for image or audio to validate your key/endpoint. It sends a lightweight probe only and does not submit jobs.
- “Save & Start Worker” saves the settings and starts the worker; outputs land under `~/Downloads/PromptOrchestrator/output/<job_id>/`.
- “Stop Worker” stops the background worker.
- Video/animation remain gated in core builds and show as "coming soon" in the UI.
- New UX helpers for next build: Quickstart tile (dismissable), diagnostics toggle (posts to `/telemetry` when enabled), job stats counters, and a local “Recent & Presets” list you can re-apply with one click.

## Using real image and audio providers

The app can call any JSON-based image or text-to-speech API when you provide keys/endpoints via the UI or env. If keys/endpoints are missing, it stays in stub mode.

1. Start the backend:
   ```bash
   uvicorn prompt_orchestrator.server:app --host 127.0.0.1 --port 8060
   ```
2. Open `PromptOrchestrator.app`, then in Worker Control:
   - Modalities: `visual,audio` (video/animation stay locked in core builds)
   - Image API Key + Image Endpoint: your image provider key and POST endpoint.
   - Audio API Key + Audio Endpoint: your TTS provider key and POST endpoint.
3. Click “Save & Start Worker”, then submit visual and audio prompts.
4. Outputs land in `~/Downloads/PromptOrchestrator/output/<job_id>/preview.png` and `~/Downloads/PromptOrchestrator/output/<job_id>/audio.<format>`. If keys/endpoints are missing, the app writes stub outputs (blue PNG + `audio_stub.txt`).

### Stub vs real switch

- `PO_REAL_PROVIDERS=0` (varsayılan) → tamamen offline stub (mavi preview.png + audio_stub.txt).
- `PO_REAL_PROVIDERS=1` → gerçek provider’lar devrede; anahtar yoksa yine stub’a düşer.
- The app bundle never embeds keys; users enter their own keys/endpoints in Worker Control. Endpoints are fully user-controlled; no provider defaults are hardcoded.

### Worker vs pipeline mode

- Desktop akışında `PO_PROCESS_MODE=worker` kullanın; jobs_worker kuyruğu claim edip gerçek render yapar (desktop/main.py bunu env’de set eder).
- Hızlı stub demo için backend’i `PO_PROCESS_MODE=pipeline` ile çalıştırabilirsiniz; bu durumda jobs_worker gerekmeden inline stub pipeline devreye girer.
- Video/animation routes are gated in core builds; only visual + audio are enabled by default.

## Clean up before recording

1. Stop backend and worker if running.
2. Open a terminal:
   ```bash
   cd ~/tools/prompt_orchestrator
   source .venv/bin/activate
   ```
3. Run the cleanup script to clear old jobs/outputs:
   ```bash
   ./scripts/clean_samples.sh
   ```
4. Restart backend (`PO_PROCESS_MODE=worker`) and the worker, then submit new prompts. Recent Jobs and `~/Downloads/PromptOrchestrator/output/` will start fresh.

### Optional one-click build

Use `tools/prompt_orchestrator/desktop/build_app.command` to rebuild via Finder double-click.

## Backend smoke test (macOS)

Use the bundled smoke test to verify the FastAPI backend before recording a demo:

```bash
cd tools/prompt_orchestrator
python3 desktop/smoke_test_backend.py
```

This runs the app in-process (no external services), calls `http://localhost:8060/health` for `status=ok`, queues visual + audio jobs, and lists jobs using an isolated temp queue file.

## App Store screenshots (macOS)

Use the helper script to crop/resample screenshots to 16:10 (default 2880x1800) and zip them for App Store upload.

```bash
# Local macOS zsh
cd ~/tools/prompt_orchestrator
VERSION="0.1.0"
STAMP="$(date +%Y%m%d-%H%M%S)"
RAW_DIR="$HOME/Desktop/PO_AppStore_RAW"
OUT_DIR="app_release/submissions/macos/v${VERSION}_${STAMP}/screenshots_macos_2880x1800"
bash scripts/prepare_macos_appstore_screenshots.sh "$RAW_DIR" "$OUT_DIR" 2880 1800
```

The script outputs `macos_01.png`, `macos_02.png`, ... inside the output folder. If you want a zip, pass `1` as the 5th argument.

## Mac App Store / TestFlight packaging (MAS)

To build the MAS-signed package (0.1.0) with your provisioning profile:

1) Download the MAS provisioning profile from Apple Developer (example path):  
   `~/Downloads/PromptOrchestrator_MAS_2025.provisionprofile`

2) Build and package:
```bash
export PROMPT_ORCHESTRATOR_VERSION=0.1.0
export PROVISION_PROFILE="$HOME/Downloads/PromptOrchestrator_MAS_2025.provisionprofile"
cd ~/tools/prompt_orchestrator
./build_app.command          # builds PromptOrchestrator.app
cd desktop/dist
../build_mas_pkg.sh          # produces PromptOrchestrator-MAS.pkg
```

The MAS script:
- Builds an Assets.car from `assets/AppIcon1024.png` (fails fast if missing) and verifies it is present,
- Locates/embeds the provisioning profile (uses `PROVISION_PROFILE`/`MAS_PROVISION_PROFILE` or auto-detects from `~/Library/MobileDevice/Provisioning Profiles`),
- Applies sandbox entitlements aligned with the MAS profile (`com.metacortexstudio.PromptOrchestrator`),
- Clears quarantine/xattr flags (no `com.apple.quarantine` remains),
- Signs with the 3rd Party Mac Developer certs,
- Outputs `desktop/dist/PromptOrchestrator-MAS.pkg` ready for Transporter/TestFlight upload.

## Run backend manually (dev)

When you need a live backend outside the packaged app:

```bash
cd ~/tools/prompt_orchestrator
source .venv/bin/activate
python3 server.py    # serves kiosk/api on http://localhost:8060
```

If you ever need the Windows-first layout (port 8070) on macOS, export `PYTHONPATH="$PWD/src"` and run `python -m prompt_orchestrator.server`, but the macOS app + kiosk use the 8060 backend above.

## CLI quick start

### macOS CLI (8060 legacy API)

```bash
# Local macOS zsh
cd ~/tools/prompt_orchestrator
python3 client_cli.py --host http://localhost:8060 --submitter desktop "High-res render of the atrium"
python3 jobs_worker.py --host http://localhost:8060 --worker-id mac-worker --modalities visual --routes image_orchestrator --dry-run
```

Use `worker_cli.py --once` to inspect queue claims without invoking external APIs.

### Windows Typer CLI (8070 FastAPI)

```powershell
# Windows PowerShell
cd tools\prompt_orchestrator
set PYTHONPATH=%CD%\src
python -m prompt_orchestrator.cli send "High-res sprite sheet for the barn" --state-path %CD%\data\queue_state_windows.json
python -m prompt_orchestrator.cli list-presets
python -m prompt_orchestrator.cli export-manifest --dest .\manifests_export
```

Use `--output-root`, `--manifest-dir`, and `--log-path` when you want the queue, manifests, and logs to stay in a custom folder (e.g., inside a temp directory during tests).

## Build steps (Windows)

Prereqs on win-dev-01: Python 3.11 (py launcher), WebView2 runtime, .NET 8 SDK, Windows SDK + VS Build Tools (C++ workload) for `makeappx`/`signtool`.

Canonical EXE/ZIP build (repo root `C:\Users\azureuser\Documents\prompt_orchestrator\tools\prompt_orchestrator`):

```powershell
cd C:\Users\azureuser\Documents\prompt_orchestrator\tools\prompt_orchestrator
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv -SkipSign
```

Signed EXE/ZIP (env names only):

```powershell
$env:WINDOWS_CERT_PFX_PATH="<WINDOWS_CERT_PFX_PATH>"
$env:WINDOWS_CERT_PASSWORD_ENV="WINDOWS_CERT_PASSWORD"
cd C:\Users\azureuser\Documents\prompt_orchestrator\tools\prompt_orchestrator
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv
```

Outputs: `desktop/dist/windows/PromptOrchestrator/PromptOrchestrator.exe` and `desktop/dist/windows/PromptOrchestrator-windows.zip`. `-EmbedEnv` copies `~/secure_env/production.env` (if present) to `.env` beside the exe.

### Windows build from Mac + Azure VM

Mac (repo root `~/tools/prompt_orchestrator`): create a clean sync zip and move it to win-dev-01 (Downloads/Documents):

```bash
cd ~/tools/prompt_orchestrator
python3.11 -m venv .venv-win-sync
source .venv-win-sync/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r desktop/requirements.txt
zip -r ../PromptOrchestrator-repo-windows-sync.zip . -x '*.git/*' '*/dist/*' '*/build/*' '.venv/*' '.venv-win-sync/*' 'logs/*' 'app_release/*' 'jobs_worker.log'
echo "$PWD/../PromptOrchestrator-repo-windows-sync.zip"
```

win-dev-01 (PowerShell): replace the repo, then rebuild unsigned (use the signed command above when signing env vars are present):

```powershell
$dest="$HOME\Documents\prompt_orchestrator"
if (Test-Path $dest) { Rename-Item -Path $dest -NewName ("prompt_orchestrator_old_" + (Get-Date -Format "yyyyMMddHHmmss")) }
Expand-Archive -Path "$HOME\Downloads\PromptOrchestrator-repo-windows-sync.zip" -DestinationPath "$HOME\Documents\prompt_orchestrator" -Force
cd "$HOME\Documents\prompt_orchestrator\tools\prompt_orchestrator"
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv -SkipSign
```

Windows desktop runs the bundled FastAPI on `http://localhost:8070` by default (macOS stays on 8060); the kiosk defaults follow the platform and can be overridden in the Worker Control panel.

### Windows builds (Store vs side-load)
- Side-load/zip: run `desktop/package_windows.ps1` (as above) to produce the exe folder + `PromptOrchestrator-windows.zip`.
- Store MSIX: after the exe build, run `desktop/package_windows_store.ps1` on win-dev-01. Requires envs: `WINDOWS_CERT_PFX_PATH`, `WINDOWS_CERT_PASSWORD_ENV` for signing, plus `WINDOWS_STORE_IDENTITY_NAME`, `WINDOWS_STORE_PUBLISHER`, `WINDOWS_STORE_VERSION` (default 1.0.0.0), optional display/publisher names and description. Use `-SkipSign` to validate-pack without signing if needed (Store upload expects a signed MSIX). Output: `desktop/dist/windows_store/PromptOrchestrator.msix`.
