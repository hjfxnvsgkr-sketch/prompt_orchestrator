#!/usr/bin/env python3
"""Typer-based CLI for Prompt Orchestrator (Windows-first)."""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path
from typing import Iterable, Optional

import requests
import typer

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from prompt_orchestrator import LOG_DIR, ROOT, SAMPLES_DIR  # type: ignore  # noqa: E402
from prompt_orchestrator.jobs import JobQueue, JobStatus, ManifestWriter, WatchFolder  # type: ignore  # noqa: E402
from prompt_orchestrator.pipeline import PromptPipeline  # type: ignore  # noqa: E402
from prompt_orchestrator.presets import PresetStore  # type: ignore  # noqa: E402

app = typer.Typer(help="Prompt Orchestrator CLI (Windows-first build).", add_completion=False, no_args_is_help=True)

STATE_PATH = ROOT / "data" / "queue_state_windows.json"


def _queue(state_path: Path) -> JobQueue:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    return JobQueue(state_path)


def _pipeline(preset_store: PresetStore, output_root: Optional[Path], log_path: Optional[Path]) -> PromptPipeline:
    return PromptPipeline(preset_store, output_root=output_root, log_path=log_path)


def _manifest_writer(manifest_dir: Optional[Path]) -> ManifestWriter:
    return ManifestWriter(manifest_dir) if manifest_dir else ManifestWriter()


def _iter_prompts(path: Path) -> Iterable[str]:
    if not path.exists():
        raise FileNotFoundError(path)
    suffix = path.suffix.lower()
    if suffix in {".json", ".jsonl"}:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
                prompt = payload.get("prompt")
                if prompt:
                    yield str(prompt)
            except json.JSONDecodeError:
                continue
    else:
        for line in path.read_text(encoding="utf-8").splitlines():
            text = line.strip()
            if text:
                yield text


def _upgrade_message(resp: requests.Response) -> Optional[str]:
    if resp.status_code not in (400, 403):
        return None
    feature = None
    detail = None
    try:
        payload = resp.json()
        if isinstance(payload, dict):
            if payload.get("error") == "upgrade_required":
                feature = payload.get("feature") or "video/animation"
            detail = payload.get("detail") or payload.get("code") or payload.get("error")
            if isinstance(detail, dict) and detail.get("error") == "upgrade_required":
                feature = detail.get("feature") or "video/animation"
        else:
            detail = payload
    except ValueError:
        detail = resp.text
    if not feature and isinstance(detail, str) and "upgrade_required" in detail:
        feature = detail.split(":", 1)[-1].strip() if ":" in detail else "video/animation"
    if feature:
        return f"Plan does not allow {feature}; requires Studio plan."
    return None


def _send_to_api(api: str, prompt: str, modality: str, preset: Optional[str], submitter: str, target_dir: Optional[str], payload: dict) -> None:
    api = api.rstrip("/")
    body = {
        "prompt": prompt,
        "modality": modality if modality != "auto" else None,
        "submitter": submitter,
        "target_dir": target_dir,
        "payload": {**payload, "preset": preset} if preset else payload,
    }
    resp = requests.post(f"{api}/jobs", json=body, timeout=20)
    upgrade = _upgrade_message(resp)
    if upgrade:
        typer.echo(upgrade)
        raise typer.Exit(code=2)
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), indent=2))


@app.command()
def send(
    prompt: Optional[str] = typer.Argument(None, help="Prompt text"),
    from_file: Optional[Path] = typer.Option(None, help="Read prompts from a file (txt/json/jsonl)."),
    modality: str = typer.Option("auto", help="Modality override (auto/visual/audio/game)."),
    preset: Optional[str] = typer.Option(None, help="Preset name (matches data/presets/*.yaml)."),
    submitter: str = typer.Option("cli", help="Submitter identifier."),
    target_dir: Optional[str] = typer.Option(None, help="Optional target directory hint."),
    payload: Optional[str] = typer.Option(None, help="Extra JSON payload per job."),
    state_path: Path = typer.Option(STATE_PATH, help="Queue state path when processing locally."),
    manifest_dir: Optional[Path] = typer.Option(None, help="Manifest directory when processing locally."),
    output_root: Optional[Path] = typer.Option(None, help="Output directory for local processing."),
    log_path: Optional[Path] = typer.Option(None, help="Log file path for local processing."),
    api: Optional[str] = typer.Option(None, help="POST to FastAPI server instead of local queue."),
) -> None:
    """Send a single prompt or a batch from file."""
    prompts: list[str] = []
    if from_file:
        prompts.extend(list(_iter_prompts(from_file)))
    if prompt:
        prompts.append(prompt)
    if not prompts:
        typer.echo("No prompts provided. Pass text or --from-file.")
        raise typer.Exit(code=1)

    payload_dict = json.loads(payload) if payload else {}
    preset_store = PresetStore()

    if api:
        for item in prompts:
            _send_to_api(api, item, modality, preset, submitter, target_dir, payload_dict)
        return

    queue = _queue(state_path)
    pipeline = _pipeline(preset_store, output_root, log_path)
    manifest = _manifest_writer(manifest_dir)

    for item in prompts:
        job = queue.enqueue(item, modality=modality, preset=preset, submitter=submitter, target_dir=target_dir, payload=payload_dict)
        try:
            result = pipeline.process(job, preset_name=preset)
        except ValueError as exc:
            message = str(exc)
            if "upgrade_required" in message:
                capability = message.split(":", 1)[-1].strip() if ":" in message else "video/animation"
                typer.echo(f"Plan does not allow {capability}; requires Studio plan.")
                raise typer.Exit(code=2)
            raise
        queue.mark_complete(job.id, result_path=str(result.output_path))
        manifest.append(result.manifest_entry)
        typer.echo(f"{job.id}: {result.modality}/{result.route} -> {result.output_path}")


@app.command("list-jobs")
def list_jobs(
    status: Optional[str] = typer.Option(None, help="Filter by status"),
    state_path: Path = typer.Option(STATE_PATH, help="Queue state path to read from."),
) -> None:
    """List jobs from the local queue file."""
    queue = _queue(state_path)
    job_status = JobStatus(status) if status else None
    for job in queue.list(status=job_status):
        typer.echo(f"{job.id} [{job.status}] {job.prompt[:60]} (preset={job.preset or 'auto'})")


@app.command("list-presets")
def list_presets() -> None:
    """List available presets under data/presets/."""
    preset_store = PresetStore()
    presets = preset_store.list_presets()
    for preset in presets:
        typer.echo(f"{preset.name} ({preset.kind}) -> {preset.config.get('description', 'n/a')}")


@app.command("watch-folder")
def watch_folder(
    path: Path = typer.Argument(..., help="Directory to watch for .txt prompt files."),
    preset: str = typer.Option("visual", help="Preset to apply when processing watched prompts."),
    modality: str = typer.Option("auto", help="Modality override for watched prompts."),
    iterations: Optional[int] = typer.Option(3, help="Number of polling iterations (None for infinite)."),
    interval: float = typer.Option(2.0, help="Seconds between scans."),
    state_path: Path = typer.Option(STATE_PATH, help="Queue state path when processing locally."),
    manifest_dir: Optional[Path] = typer.Option(None, help="Manifest directory when processing locally."),
    output_root: Optional[Path] = typer.Option(None, help="Output directory for generated assets."),
    log_path: Optional[Path] = typer.Option(None, help="Log file path for local processing."),
) -> None:
    """Watch a folder for .txt prompts and auto-process them."""
    queue = _queue(state_path)
    pipeline = _pipeline(PresetStore(), output_root, log_path)
    manifest = _manifest_writer(manifest_dir)
    watch_dir = path
    watch_dir.mkdir(parents=True, exist_ok=True)

    def on_enqueued(job):
        result = pipeline.process(job, preset_name=preset)
        queue.mark_complete(job.id, result_path=str(result.output_path))
        manifest.append(result.manifest_entry)
        typer.echo(f"[watch] {job.id} -> {result.output_path}")

    watcher = WatchFolder(watch_dir, queue, on_enqueued=on_enqueued)
    typer.echo(f"Watching {watch_dir} (iterations={iterations}, interval={interval}s)")
    watcher.start(interval=interval, iterations=iterations, modality=modality, preset=preset)
    typer.echo("Watch loop finished.")


@app.command("sample-batch")
def sample_batch() -> None:
    """Send the sample prompts under samples/input/ to the local queue."""
    sample_file = SAMPLES_DIR / "input" / "demo_prompts.txt"
    if not sample_file.exists():
        typer.echo(f"Missing sample file: {sample_file}")
        raise typer.Exit(code=1)
    send(from_file=sample_file)  # type: ignore[arg-type]


@app.command("export-manifest")
def export_manifest(
    dest: Path = typer.Option(Path("manifests_export"), help="Directory to copy manifest files into."),
    manifest_dir: Optional[Path] = typer.Option(None, help="Source manifest directory (defaults to local queue manifests)."),
) -> None:
    """Copy manifest outputs to a destination folder."""
    writer = _manifest_writer(manifest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    for path in (writer.json_path, writer.csv_path):
        target = dest / path.name
        shutil.copy2(path, target)
    typer.echo(f"Exported manifest files to {dest}")


@app.command("tail-log")
def tail_log(lines: int = typer.Option(10, help="Number of log lines to print")) -> None:
    """Print the last N lines of the pipeline log."""
    log_path = LOG_DIR / "pipeline_sample.log"
    if not log_path.exists():
        typer.echo("Log file not found. Run a job first.")
        raise typer.Exit(code=1)
    content = log_path.read_text(encoding="utf-8").splitlines()[-lines:]
    for line in content:
        typer.echo(line)


def main() -> int:
    app()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
