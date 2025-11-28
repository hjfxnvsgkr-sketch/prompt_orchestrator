from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# Fixed paths/port for the GPU host.
REPO_ROOT = Path("/home/poadmin/tools/prompt_orchestrator").resolve()
RUNNER_PATH = (REPO_ROOT / "run_po_cycle.sh").resolve()
STATE_PATH = (REPO_ROOT / "logs" / "run_po_cycle_state.json").resolve()
LOG_PATH = (REPO_ROOT / "logs" / "run_po_cycle.log").resolve()
INTERVAL_PATH = Path("/home/poadmin/inbox_interval.conf").resolve()
TAIL_LINES_DEFAULT = 100
TAIL_LINES_MAX = 1000
HOST = "127.0.0.1"
PORT = 8090

app = FastAPI(title="Prompt Orchestrator Cloud Agent", version="0.2.0")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_log_dir() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


def append_agent_log(message: str) -> None:
    ensure_log_dir()
    LOG_PATH.touch(exist_ok=True)
    timestamp = utc_now()
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(f"[{timestamp}] [agent] {message}\n")


def load_state() -> dict:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def tail_log(lines: int) -> list[str]:
    if not LOG_PATH.exists():
        return []
    try:
        content = LOG_PATH.read_text(encoding="utf-8").splitlines()
        return content[-lines:]
    except OSError:
        return []


def run_cycle(reason: Optional[str]) -> tuple[int, str, str, str, str, dict]:
    if not RUNNER_PATH.exists():
        raise HTTPException(status_code=500, detail=f"Runner not found at {RUNNER_PATH}")
    if not os.access(RUNNER_PATH, os.X_OK):
        raise HTTPException(status_code=500, detail=f"Runner is not executable: {RUNNER_PATH}")

    env = os.environ.copy()
    env["REPO_ROOT"] = str(REPO_ROOT)
    append_agent_log(f"Triggering run_po_cycle.sh (reason={reason or 'unspecified'})")
    result = subprocess.run(
        [str(RUNNER_PATH)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    state = load_state()
    last_commit = state.get("last_commit", "unknown")
    last_message = state.get("last_message", "unknown")
    status = state.get("status", "unknown")
    short_message = f"status={status}, last_commit={last_commit}, last_message={last_message}"
    return result.returncode, last_commit, short_message, result.stdout, result.stderr, state


class RunRequest(BaseModel):
    reason: Optional[str] = Field(default=None, description="Why the run was triggered")


class IntervalRequest(BaseModel):
    seconds: int = Field(gt=0, description="Interval in seconds for sync timer")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "repo_root": str(REPO_ROOT)}


@app.post("/run")
def trigger_run(payload: RunRequest) -> dict:
    exit_code, last_commit, short_message, stdout, stderr, state = run_cycle(payload.reason)
    response = {
        "success": exit_code == 0,
        "exit_code": exit_code,
        "last_commit": last_commit,
        "short_message": short_message,
        "state": state,
        "stdout": stdout,
        "stderr": stderr,
        "log_tail": tail_log(50),
    }
    return response


@app.post("/interval")
def set_interval(payload: IntervalRequest) -> dict:
    INTERVAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    INTERVAL_PATH.write_text(f"{payload.seconds}\n", encoding="utf-8")
    append_agent_log(f"Updated interval to {payload.seconds} seconds at {INTERVAL_PATH}")
    return {"interval_seconds": payload.seconds, "path": str(INTERVAL_PATH)}


@app.get("/status")
def status() -> dict:
    state = load_state()
    last_run = state.get("last_run")
    exit_code = state.get("exit_code")
    status_text = state.get("status")
    return {
        "last_run": last_run,
        "exit_code": exit_code,
        "status": status_text,
        "log_tail": tail_log(50),
        "log_path": str(LOG_PATH),
        "state_path": str(STATE_PATH),
        "last_log_mtime": LOG_PATH.stat().st_mtime if LOG_PATH.exists() else None,
    }


@app.get("/logs")
def logs(lines: int = TAIL_LINES_DEFAULT) -> dict:
    capped_lines = min(max(lines, 1), TAIL_LINES_MAX)
    return {"lines": tail_log(capped_lines), "log_path": str(LOG_PATH), "requested": lines}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("automation.po_http_agent:app", host=HOST, port=PORT, reload=False)
