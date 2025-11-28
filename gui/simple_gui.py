#!/usr/bin/env python3
"""Lightweight Tkinter GUI for Prompt Orchestrator."""

from __future__ import annotations

import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator.jobs import JobQueue, ManifestWriter  # type: ignore  # noqa: E402
from prompt_orchestrator.pipeline import PromptPipeline  # type: ignore  # noqa: E402
from prompt_orchestrator.presets import PresetStore  # type: ignore  # noqa: E402


class OrchestratorGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Prompt Orchestrator (Windows)")
        self.geometry("640x420")

        self.preset_store = PresetStore()
        self.queue = JobQueue(ROOT / "data" / "queue_state_windows.json")
        self.pipeline = PromptPipeline(self.preset_store)
        self.manifest = ManifestWriter()

        self._build_widgets()

    def _build_widgets(self) -> None:
        ttk.Label(self, text="Prompt").pack(anchor="w", padx=12, pady=(12, 4))
        self.prompt_text = tk.Text(self, height=6)
        self.prompt_text.pack(fill="x", padx=12)

        options_frame = ttk.Frame(self)
        options_frame.pack(fill="x", padx=12, pady=8)

        ttk.Label(options_frame, text="Modality").grid(row=0, column=0, sticky="w")
        self.modality_var = tk.StringVar(value="auto")
        ttk.Combobox(options_frame, textvariable=self.modality_var, values=["auto", "visual", "audio", "game"], width=12).grid(
            row=1, column=0, sticky="w"
        )

        ttk.Label(options_frame, text="Preset").grid(row=0, column=1, padx=(12, 0), sticky="w")
        preset_names = [preset.name for preset in self.preset_store.list_presets()] or ["visual", "audio"]
        self.preset_var = tk.StringVar(value=preset_names[0])
        ttk.Combobox(options_frame, textvariable=self.preset_var, values=preset_names, width=16).grid(
            row=1, column=1, padx=(12, 0), sticky="w"
        )

        ttk.Label(options_frame, text="Target dir").grid(row=0, column=2, padx=(12, 0), sticky="w")
        self.target_entry = ttk.Entry(options_frame, width=28)
        self.target_entry.grid(row=1, column=2, padx=(12, 0), sticky="w")

        ttk.Button(self, text="Send prompt", command=self._on_send).pack(pady=10)
        self.status_var = tk.StringVar(value="Idle")
        ttk.Label(self, textvariable=self.status_var, foreground="#0a66c2").pack(pady=4)

    def _on_send(self) -> None:
        prompt = self.prompt_text.get("1.0", tk.END).strip()
        if not prompt:
            messagebox.showwarning("Prompt missing", "Write a prompt before submitting.")
            return
        modality = self.modality_var.get() or "auto"
        preset = self.preset_var.get() or None
        target_dir = self.target_entry.get().strip() or None

        self.status_var.set("Queueing prompt...")
        threading.Thread(target=self._process_prompt, args=(prompt, modality, preset, target_dir), daemon=True).start()

    def _process_prompt(self, prompt: str, modality: str, preset: str | None, target_dir: str | None) -> None:
        job = self.queue.enqueue(prompt, modality=modality, preset=preset, submitter="gui", target_dir=target_dir)
        result = self.pipeline.process(job, preset_name=preset)
        self.queue.mark_complete(job.id, result_path=str(result.output_path))
        self.manifest.append(result.manifest_entry)
        self.status_var.set(f"Done: {job.id} ({result.modality}/{result.route})")
        messagebox.showinfo("Job completed", f"Job {job.id} finished with output at {result.output_path}")


def main() -> int:
    app = OrchestratorGUI()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
