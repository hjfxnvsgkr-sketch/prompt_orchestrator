from __future__ import annotations

import sys
from pathlib import Path

from typer.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import cli as typer_cli  # type: ignore  # noqa: E402

runner = CliRunner()


def test_typer_send_and_export_manifest(tmp_path: Path) -> None:
    state_path = tmp_path / "queue.json"
    manifest_dir = tmp_path / "manifests"
    output_root = tmp_path / "output"
    log_path = tmp_path / "logs" / "pipeline.log"

    result = runner.invoke(
        typer_cli.app,
        [
            "send",
            "High-res image prompt",
            "--state-path",
            str(state_path),
            "--manifest-dir",
            str(manifest_dir),
            "--output-root",
            str(output_root),
            "--log-path",
            str(log_path),
        ],
    )
    assert result.exit_code == 0, result.output
    assert state_path.exists()
    assert manifest_dir.joinpath("jobs_manifest.json").exists()
    assert output_root.exists()

    export_dest = tmp_path / "exported"
    export = runner.invoke(
        typer_cli.app,
        [
            "export-manifest",
            "--manifest-dir",
            str(manifest_dir),
            "--dest",
            str(export_dest),
        ],
    )
    assert export.exit_code == 0, export.output
    assert export_dest.joinpath("jobs_manifest.json").exists()
    assert export_dest.joinpath("jobs_manifest.csv").exists()


def test_typer_list_presets() -> None:
    result = runner.invoke(typer_cli.app, ["list-presets"])
    assert result.exit_code == 0, result.output
    assert "visual" in result.output.lower()
