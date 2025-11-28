# CLI Testing

Pytest coverage for the CLIs includes:
- Typer CLI (`send`, `list-presets`, `export-manifest`)
- Legacy CLIs (`client_cli.py`, `worker_cli.py`, `jobs_worker.py` dry-run)

## Run

```bash
# Local macOS zsh / generic bash
cd ~/tools/prompt_orchestrator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest tests/test_cli_commands.py tests/test_legacy_clis.py
```

Notes:
- Tests patch network calls, so no external services are contacted.
- Typer CLI tests pass `--state-path`/`--output-root`/`--manifest-dir`/`--log-path` to keep artifacts inside the test temp directory.
