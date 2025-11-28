# Prompt Orchestrator Desktop Build

This folder contains the pywebview-based launcher and PyInstaller build script.

## Environment

- Shared runtime (desktop, CLI, kiosk): set `PO_BACKEND_URL` (and optional `PO_API_KEY`) plus worker connectors `LEONARDO_API_KEY`, `AUDIO_API_KEY`, `DEFAULT_AI_KEY` and their endpoint overrides when you want local jobs to call external providers. See `docs/config_keys.md` for the full list.
- macOS signing/notarization: export `CODESIGN_IDENTITY` (and optional `CODESIGN_ENTITLEMENTS`) plus `NOTARY_APPLE_ID`, `NOTARY_TEAM_ID`, `NOTARY_APP_SPECIFIC_PW`. Real values live under `~/secure_env/production.env`; the packaging scripts read them from the shell.
- Windows signing: `desktop/package_windows.ps1` reads `WINDOWS_PFX_PATH` + `WINDOWS_PFX_PASSWORD` (or the `WINDOWS_CERT_*` aliases) when `-SkipSign` is not passed. A template `.env.windows.example` at the repo root carries demo values you can copy to `desktop/dist/PromptOrchestrator/.env` or embed via `-EmbedEnv`.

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

- Sağ üstte API URL alanını kendi sunucu adresinize ayarlayın (`http://localhost:8060` varsayılan).
- Soldaki “Worker Control” paneline:
  - Worker ID (örn. `desktop-worker`)
  - Modalities: `visual` (görsel modeller) ve/veya `audio`
  - Image API Key (örn. Leonardo/ChatGPT image anahtarı) ve gerekirse endpoint
  - Audio API Key + endpoint (11labs vb.)
- “Save & Start Worker” butonu env’i kaydedip worker’ı başlatır; görsel/ses işleri sırayla seçtiğiniz servis(ler)e gönderilir.
- “Stop Worker” ile arka plan çalışanı durdurabilirsiniz.

### Optional one-click build

Use `tools/prompt_orchestrator/desktop/build_app.command` to rebuild via Finder double-click.

## Backend smoke test (macOS)

Use the bundled smoke test to verify the FastAPI backend before recording a demo:

```bash
cd tools/prompt_orchestrator
python3 desktop/smoke_test_backend.py
```

This runs the app in-process (no external services), calls `http://localhost:8060/health` for `status=ok`, queues a dummy prompt, and lists jobs using an isolated temp queue file.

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

Requires Python 3.11, WebView2 runtime, and VS Build Tools (C++ workload). Run on a Windows runner:

```powershell
pwsh ./package_windows.ps1 -PythonLauncher py -PythonVersion 3.11
```

The script creates a venv, builds to `desktop/dist/windows/PromptOrchestrator`, zips the portable folder, copies `.env.windows.example`, and can optionally embed `~/secure_env/production.env` (`-EmbedEnv`) and sign with `signtool` when `-PfxPath`/`-PfxPassword` are provided.
