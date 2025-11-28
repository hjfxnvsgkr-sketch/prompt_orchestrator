# Repository Guidelines

## Project Structure & Module Organization
- `src/prompt_orchestrator/`: FastAPI app (`server.py`), queue + manifest layer (`jobs.py`), routing pipeline (`pipeline.py`), presets (`presets.py`), Typer CLI entry (`cli.py`), exporters (`exporters.py`).
- Entry points: `client_cli.py` (legacy API client), `worker_cli.py`/`jobs_worker.py` (queue + dispatcher), `gui/simple_gui.py` (Tkinter), `kiosk/` (static web kiosk), `desktop/` (PyInstaller packaging), `scripts/` (helpers), `data/presets/` (YAML presets), `samples/` (demo inputs/outputs), `logs/`, `tests/`.

## Build, Test, and Development Commands
- Env: `python -m venv .venv && source .venv/bin/activate` (PowerShell: `.\.venv\Scripts\activate`); `pip install -r requirements.txt`; set `PYTHONPATH` to `src` (`export PYTHONPATH=$PWD/src` or `set PYTHONPATH=%CD%\\src`).
- API server: `python -m prompt_orchestrator.server` (health at http://localhost:8070/health).
- CLI: `python -m prompt_orchestrator.cli send "Wide 3D render..."`; list presets with `... cli list-presets`; legacy client: `python client_cli.py --submitter dev-a --target-dir Assets/Scene "Prompt"`.
- Workers: `python jobs_worker.py --host http://localhost:8070 --worker-id local --modalities visual`; GUI: `python gui/simple_gui.py`; kiosk: open `kiosk/index.html`.
- Tests: `python -m pytest tests -q`; classifier check `python scripts/test_classifier.py`; worker dry-run `PO_HOST=http://localhost:8060 python scripts/test_worker.py`.
- Packaging: macOS app `./build_app.sh`; Windows onefile: `pyinstaller --onefile --name PromptOrchestrator --add-data "data;data" --add-data "samples;samples" src/prompt_orchestrator/server.py`.

## Coding Style & Naming Conventions
- Python 3 with PEP 8 defaults: 4-space indents, snake_case for functions/vars, PascalCase for classes, UPPER_SNAKE for constants; type hints expected throughout (`PromptPipeline`, FastAPI deps).
- Prefer `pathlib.Path`, dataclasses, and explicit dependency injection (see `server.get_queue`/`get_pipeline`). Use `logging` over prints; keep log files in `logs/` and avoid noisy stdout in workers.
- Keep presets/config in YAML under `data/presets/`; sample outputs in `samples/output/` should stay lightweight and UTF-8 text/PNG only.

## Testing Guidelines
- Pytest is the primary harness (`tests/test_api.py`, `tests/test_pipeline.py` show patterns). Use `tmp_path` for filesystem interactions and FastAPI dependency overrides when spinning up `TestClient`.
- Cover classification, routing, manifest writing, and job lifecycle; add dry-run stubs instead of hitting external APIs. Include minimal sample files only when needed and clean them up in tests.
- For new CLIs or routes, exercise both success and error responses; prefer deterministic timestamps/IDs via fixtures or overrides.

## Commit & Pull Request Guidelines
- No VCS history is present here; follow imperative subjects (e.g., "Add manifest retry logging") with short bodies on scope and risk.
- Note platform focus (Windows vs macOS/Linux) and any impact on packaged artifacts. Include validation steps (commands run, screenshots for kiosk/GUI) and sample payloads for new API/CLI behaviors.
- PR descriptions should link issues when applicable, call out new env vars, and flag breaking changes to manifest formats or queue schema.
