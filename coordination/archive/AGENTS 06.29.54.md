# Repository Guidelines

## Project Structure & Module Organization
- Core app lives in `src/prompt_orchestrator/`: FastAPI server (`server.py`), routing pipeline (`pipeline.py`), queue/manifest layer (`jobs.py`), presets (`presets.py`), Typer CLI (`cli.py`), exporters (`exporters.py`).
- Entry points: legacy client `client_cli.py`, workers `worker_cli.py`/`jobs_worker.py`, Tk GUI `gui/simple_gui.py`, static kiosk `kiosk/`, PyInstaller packaging `desktop/`, helper scripts `scripts/`, presets `data/presets/`, demos `samples/`, logs `logs/`, tests `tests/`.

## Build, Test, and Development Commands
- Create env: `python -m venv .venv && source .venv/bin/activate` then `pip install -r requirements.txt`; set `PYTHONPATH=$PWD/src`.
- Run API: `python -m prompt_orchestrator.server` (health at http://localhost:8070/health).
- CLI: `python -m prompt_orchestrator.cli send "Wide 3D render..."`; list presets with `python -m prompt_orchestrator.cli list-presets`.
- Workers: `python jobs_worker.py --host http://localhost:8070 --worker-id local --modalities visual`.
- GUI/Kiosk: `python gui/simple_gui.py`; open `kiosk/index.html`.
- Tests: `python -m pytest tests -q`; classifier check `python scripts/test_classifier.py`; worker dry-run `PO_HOST=http://localhost:8060 python scripts/test_worker.py`.

## Coding Style & Naming Conventions
- Python 3, PEP 8: 4-space indents; snake_case for funcs/vars, PascalCase for classes, UPPER_SNAKE for constants; type hints expected.
- Prefer `pathlib.Path`, dataclasses, explicit dependency injection (see `server.get_queue`/`get_pipeline`), and `logging` over prints; keep noisy output out of workers.
- Presets/config stay in YAML under `data/presets/`; sample outputs remain lightweight text/PNG in `samples/output/`.

## Testing Guidelines
- Primary harness: `pytest`; follow patterns in `tests/test_api.py` and `tests/test_pipeline.py`.
- Use `tmp_path` for filesystem writes and FastAPI dependency overrides for deterministic IDs/timestamps; avoid real external API calls.
- Name tests after behavior (e.g., `test_manifest_written_when_job_complete`); clean up temp assets inside tests.

## Commit & Pull Request Guidelines
- Write imperative commit subjects (e.g., “Add manifest retry logging”); keep bodies short on scope and risk.
- Note platform focus (Windows vs macOS/Linux) and any packaging impacts; call out new env vars or manifest/queue schema changes.
- PRs should link issues when applicable, describe behavior changes, include validation steps (commands run; screenshots for GUI/kiosk when relevant), and flag breaking changes.

## Security & Configuration Tips
- Do not commit secrets; rely on env vars for host URLs or credentials.
- Keep logs in `logs/`; avoid noisy stdout in long-running workers.
- When adding new routes or CLIs, provide dry-run/test stubs instead of hitting external services.
