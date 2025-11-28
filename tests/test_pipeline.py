from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator.jobs import JobQueue, ManifestWriter  # type: ignore  # noqa: E402
from prompt_orchestrator.pipeline import PromptPipeline  # type: ignore  # noqa: E402
from prompt_orchestrator.presets import PresetStore  # type: ignore  # noqa: E402


def test_pipeline_classifies_and_writes_manifest(tmp_path: Path) -> None:
    preset_store = PresetStore()
    pipeline = PromptPipeline(preset_store, output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    queue = JobQueue(tmp_path / "queue.json")
    job = queue.enqueue("High-res sprite sheet for the main hero", modality="auto", preset="visual", submitter="pytest")

    result = pipeline.process(job, preset_name="visual")
    assert result.modality == "visual"
    assert result.route == "image_orchestrator"
    assert result.output_path.exists()

    manifest = ManifestWriter(tmp_path / "manifests")
    manifest.append(result.manifest_entry)
    data = manifest.json_path.read_text(encoding="utf-8")
    assert "main hero" in data
    assert manifest.csv_path.exists()
