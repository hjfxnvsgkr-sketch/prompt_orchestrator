# Configuration Keys (no secrets)

This file lists environment variable **names** only. Never commit real values.

## 1. Backend API

| Key              | Required | Scope                 | Description                                    | Example value                  |
| ---------------- | -------- | --------------------- | ---------------------------------------------- | ------------------------------ |
| `PO_BACKEND_URL` | yes      | Desktop, CLI, backend | Base URL of the Prompt Orchestrator backend    | `https://api.example.com`      |
| `PO_API_KEY`     | optional | Desktop, CLI, backend | API key / bearer token for authenticated calls | `po_live_xxxxxxxxxxxxxxxxxxxx` |

## 2. Worker / AI connectors

These are read by `desktop/main.py` → `jobs_worker.py` to call external providers; leave empty if not used.

| Key                    | Required | Description                                 |
| ---------------------- | -------- | ------------------------------------------- |
| `LEONARDO_API_KEY`     | optional | Image generation API key                    |
| `IMAGE_AI_ENDPOINT`    | optional | Override image API base URL                 |
| `AUDIO_API_KEY`        | optional | Audio generation/transcription API key      |
| `AUDIO_API_ENDPOINT`   | optional | Override audio API base URL                 |
| `ANIMATION_API_KEY`    | optional | Animation API key                           |
| `ANIMATION_API_ENDPOINT` | optional | Override animation API base URL            |
| `VIDEO_API_KEY`        | optional | Video API key                               |
| `VIDEO_API_ENDPOINT`   | optional | Override video API base URL                 |
| `DEFAULT_AI_KEY`       | optional | Fallback API key for default route          |
| `DEFAULT_AI_ENDPOINT`  | optional | Fallback endpoint for default route         |

## 3. Apple Notarization / Mac App Store

Used by macOS packaging scripts (`build_app.sh`, `package_dmg.sh`, `build_mas_pkg.sh`).

| Key                     | Required | Description                        |
| ----------------------- | -------- | ---------------------------------- |
| `APPLE_ID`              | yes      | Apple ID email used for notarization |
| `APPLE_TEAM_ID`         | yes      | Apple Developer Team ID            |
| `APPLE_APP_SPECIFIC_PW` | yes      | App-specific password for Apple ID |

## 4. Windows code signing

Used by Windows packaging (`desktop/package_windows.ps1`).

| Key                       | Required | Description                                                                        |
| ------------------------- | -------- | ---------------------------------------------------------------------------------- |
| `WINDOWS_CERT_PFX_PATH`   | yes      | Filesystem path to the code-signing PFX certificate                                |
| `WINDOWS_CERT_PASSWORD_ENV` | yes    | Name of the env var that holds the PFX password (e.g., `WINDOWS_CERT_PASSWORD`)    |

## 5. Automation / sync agent

| Key              | Required | Description                                                                |
| ---------------- | -------- | -------------------------------------------------------------------------- |
| `REPO_ROOT`      | optional | Override repository root for `run_po_cycle.sh` when not using the default |
| `PO_REPO_ROOT`   | optional | Preferred repo root for the HTTP agent and runner (default GPU path)      |
| `PO_RUNNER_PATH` | optional | Custom path to `run_po_cycle.sh` for the HTTP agent                       |
| `PO_STATE_PATH`  | optional | Override path for `logs/run_po_cycle_state.json`                          |
| `PO_LOG_PATH`    | optional | Override path for `logs/run_po_cycle.log`                                 |
| `PO_INTERVAL_PATH` | optional | Path written by `/interval` endpoint for downstream timers              |
| `PO_AGENT_HOST`  | optional | Host binding for the HTTP agent (default `0.0.0.0`)                        |
| `PO_AGENT_PORT`  | optional | Port for the HTTP agent (default `8081`)                                   |
| `PO_LOG_TAIL`    | optional | Default log tail line count for `/logs` endpoint                           |

## 6. Security notes

- Never commit real secret values to this repository.
- Real values live only in local `.env` files (outside VCS) or secure stores (CI/CD, keychain, credential manager).
- When introducing a new env var:
  - Add the **name** here,
  - Note which component uses it (desktop, backend, worker, packaging),
  - Keep actual values under `~/secure_env` or CI secrets.
