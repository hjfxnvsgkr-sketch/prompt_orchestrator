# Configuration Keys (names only, no secrets)

This file is the single source of truth for environment variable **names**. Keep actual values in `~/secure_env` or CI secrets; never commit real tokens here.

## Backend / CLI

| Key | Description | Example |
| --- | ----------- | ------- |
| `PO_BACKEND_URL` | Base URL for the Prompt Orchestrator backend (desktop, CLI, kiosk). | `https://api.example.com` |
| `PO_API_KEY` | Optional bearer/API key for authenticated backend calls. | `po_live_example` |
| `PO_HOST` | Host override for local worker smoke tests (`scripts/test_worker.py`). | `http://localhost:8060` |
| `PO_PROCESS_MODE` | Backend processing mode (`pipeline` inline stub vs `worker` queue + jobs_worker). | `worker` |
| `PO_PLAN` | Plan name for entitlement gates (`core` or `studio`, default `core`). | `core` |
| `PO_ALLOW_VIDEO` | Dev/test override to allow video modality even on the core plan. | `1` |
| `PO_ALLOW_ANIMATION` | Dev/test override to allow animation modality even on the core plan. | `1` |
| `PROMPT_ORCHESTRATOR_WEBHOOK_SECRET` | Shared secret for orchestrator webhook handler (backend). | `super-secret-token` |
| `PO_TELEMETRY_ENABLED` | `"1"` enables `/telemetry` logging to disk (no external calls). | `1` |
| `PO_TELEMETRY_LOG` | Telemetry log path (defaults to `~/Downloads/PromptOrchestrator/telemetry.log`). | `/tmp/po_telemetry.log` |

## Web / kiosk / desktop app

| Key | Description | Example |
| --- | ----------- | ------- |
| `NEXT_PUBLIC_BACKEND_URL` | Backend URL baked into kiosk/web builds (public, no secrets). | `https://api.example.com` |
| `NEXT_PUBLIC_CORE_API` | Core API base for kiosk admin/checkout flows. | `https://api.example.com` |
| `NEXT_PUBLIC_SITE_URL` | Public site base used for checkout redirects. | `https://app.example.com` |
| `NEXT_PUBLIC_CHECKOUT_SUCCESS_URL` | Optional success redirect override for checkout pages. | `https://app.example.com/checkout/success` |
| `NEXT_PUBLIC_CHECKOUT_CANCEL_URL` | Optional cancel redirect override for checkout pages. | `https://app.example.com/checkout/cancel` |
| `PO_KIOSK_ORIGIN` | Allowed origin override for kiosk/webview loads. | `app://prompt-orchestrator` |
| `PROMPT_ORCHESTRATOR_VERSION` | Version string surfaced in health endpoints/desktop window title. | `0.0.9` |

## Media providers (image / audio)

These power `jobs_worker.py`, `pipeline.py`, and the desktop Worker Control panel. They are provider-agnostic: you can plug in any HTTP JSON API that accepts a prompt/text and returns binary bytes or base64.

| Key | Description | Example |
| --- | ----------- | ------- |
| `OPENAI_API_KEY` | Default OpenAI key used for image generation when `IMAGE_API_KEY` is not set. | `sk-example` |
| `IMAGE_API_KEY` | Image provider key from Worker Control (takes priority over `OPENAI_API_KEY`). | `your-image-key` |
| `IMAGE_AI_ENDPOINT` | Image provider endpoint URL (OpenAI Images-style JSON; default is `https://api.openai.com/v1/images/generations`). | `https://api.your-image-provider.example/v1/generate` |
| `IMAGE_API_ENDPOINT` | Legacy alias for `IMAGE_AI_ENDPOINT` (desktop worker compatibility). | `https://api.your-image-provider.example/v1/generate` |
| `IMAGE_ENDPOINT` | Legacy alias for `IMAGE_AI_ENDPOINT`. | `https://api.your-image-provider.example/v1/generate` |
| `DEFAULT_IMAGE_ENDPOINT` | Optional fallback image endpoint if the primary is missing. | `https://api.backup-image.example/v1/generate` |
| `IMAGE_MODEL` | Preferred image model when calling the provider. | `gpt-image-1` |
| `IMAGE_MODEL_FALLBACK` | Fallback image model if the primary request fails. | `dall-e-3` |
| `IMAGE_SIZE` | Image size sent to the provider. | `1024x1024` |
| `AUDIO_API_KEY` | API key for your chosen text-to-speech provider. | `your-audio-key` |
| `AUDIO_API_ENDPOINT` | Audio provider endpoint URL (returns audio bytes or base64). | `https://api.your-tts.example/v1/speech` |
| `AUDIO_ENDPOINT` | Alias for `AUDIO_API_ENDPOINT` (desktop worker compatibility). | `https://api.your-tts.example/v1/speech` |
| `DEFAULT_AUDIO_ENDPOINT` | Optional fallback audio endpoint if the primary is missing. | `https://api.backup-tts.example/v1/speech` |
| `AUDIO_MODEL` | Preferred TTS model when calling OpenAI audio endpoints. | `gpt-4o-mini-tts` |
| `IMAGE_PROVIDER_NAME` | Optional label for logs/docs (human-readable only). | `openai (example)` |
| `AUDIO_PROVIDER_NAME` | Optional label for logs/docs (human-readable only). | `elevenlabs (example)` |
| `PO_REAL_PROVIDERS` | `"0"` keeps stub/offline mode; `"1"` enables real providers (falls back to stub on errors). | `1` |
| `PO_WORKER_LOG` | Optional log file path for workers. | `logs/worker.log` |
| `PO_OUTPUT_ROOT` | Override path where worker saves generated files. | `/tmp/prompt_orchestrator/output` |
| `PO_API_TIMEOUT` | Timeout (seconds) for provider HTTP calls. | `60` |

### Additional routes (optional/legacy connectors)

| Key | Description | Example |
| --- | ----------- | ------- |
| `DEFAULT_AI_KEY` | Fallback API key for the default route. | `default_demo_key` |
| `DEFAULT_AI_ENDPOINT` | Fallback endpoint for the default route. | `https://api.example.com/generate` |

### Runtime paths

| Key | Description | Example |
| --- | ----------- | ------- |
| `PO_DATA_ROOT` | Base path for data/presets when running from a read-only bundle. | `~/Downloads/PromptOrchestrator/data` |
| `PO_LOG_DIR` | Log directory override (defaults under Downloads/PromptOrchestrator). | `~/Downloads/PromptOrchestrator/logs` |
| `PO_SAMPLES_DIR` | Samples directory override (defaults under Downloads/PromptOrchestrator). | `~/Downloads/PromptOrchestrator/samples` |

### Examples (not hard-coded; for reference only)

Use these as templates; any compatible provider can be swapped in.

**OpenAI image + audio**
```bash
export IMAGE_AI_ENDPOINT="https://api.openai.com/v1/images/generations"
export IMAGE_API_KEY="$OPENAI_API_KEY"
export AUDIO_API_ENDPOINT="https://api.openai.com/v1/audio/speech"
export AUDIO_API_KEY="$OPENAI_API_KEY"
export IMAGE_PROVIDER_NAME="OpenAI (example)"
export AUDIO_PROVIDER_NAME="OpenAI TTS (example)"
# Optional OpenAI tuning:
# OPENAI_BASE_URL, OPENAI_ORG_ID, OPENAI_PROJECT, OPENAI_IMAGE_MODEL, OPENAI_IMAGE_SIZE, OPENAI_TTS_MODEL, OPENAI_TTS_VOICE, OPENAI_TTS_FORMAT
```

**ElevenLabs audio**
```bash
export AUDIO_API_ENDPOINT="https://api.elevenlabs.io/v1/text-to-speech/<voice_id>"
export AUDIO_API_KEY="$ELEVENLABS_API_KEY"
export AUDIO_PROVIDER_NAME="ElevenLabs (example)"
# Optional: ELEVENLABS_MODEL_ID, ELEVENLABS_STABILITY, ELEVENLABS_SIMILARITY
```

## Licensing / Supabase

| Key | Description | Example |
| --- | ----------- | ------- |
| `LICENSE_SUPABASE_URL` | Supabase REST URL used by the license verify API. | `https://xyz.supabase.co` |
| `LICENSE_SUPABASE_SERVICE_KEY` | Supabase service-role key for license verification. | `sbp_service_xxx` |
| `PROMPT_LICENSE_ENDPOINT` | Override endpoint for license verification in kiosk/desktop. | `https://license.example.com/api/verify` |
| `PROMPT_LICENSE_ACTIVATION` | Feature flag to expose license activation UI (`1` enables). | `1` |
| `PROMPT_LICENSE_ALLOW_STUB` | Allow fallback stub when license endpoint fails. | `1` |
| `NEXT_PUBLIC_LICENSE_*` | Frontend-safe license config (public URLs/toggles; no secrets). | `NEXT_PUBLIC_LICENSE_STATUS_URL` |
| `PROJECT_REF` | Supabase project ref used by bootstrap scripts. | `abcd1234` |
| `SUPABASE_ACCESS_TOKEN` | Supabase personal access token for CLI migrations. | `sbp_pat_example` |

## Billing / Stripe

| Key | Description | Example |
| --- | ----------- | ------- |
| `STRIPE_PUBLISHABLE_KEY` | Publishable key used by frontend checkout flows. | `pk_live_example` |
| `STRIPE_PRICE_SOLO` | Stripe Price ID for Solo plan. | `price_123` |
| `STRIPE_PRICE_STUDIO` | Stripe Price ID for Studio plan. | `price_456` |
| `STRIPE_PRICE_CONCIERGE` | Stripe Price ID for Concierge plan. | `price_789` |
| `STRIPE_WEBHOOK_SECRET` | Webhook signing secret for `/webhooks/stripe`. | `whsec_xxx` |
| `STRIPE_SUCCESS_BASE_URL` | Base URL used to build checkout success/cancel redirects. | `https://app.example.com/checkout` |

## macOS App Store / notarization

| Key | Description | Example |
| --- | ----------- | ------- |
| `CODESIGN_IDENTITY` | Developer ID Application identity for signing `.app`/`.dmg`. | `"Developer ID Application: Example (TEAMID)"` |
| `CODESIGN_ENTITLEMENTS` | Path to entitlements plist for signing (optional). | `desktop/entitlements.plist` |
| `APPLE_ID` (`NOTARY_APPLE_ID`) | Apple ID email for notarization. | `you@example.com` |
| `APPLE_TEAM_ID` (`NOTARY_TEAM_ID`) | Apple Developer Team ID. | `B2ACRK58QR` |
| `APPLE_APP_SPECIFIC_PW` (`NOTARY_APP_SPECIFIC_PW`) | App-specific password for notarization. | `abcd-efgh-ijkl-mnop` |

## Windows code signing

| Key | Description | Example |
| --- | ----------- | ------- |
| `WINDOWS_PFX_PATH` | Path to the code-signing PFX used by `desktop/package_windows.ps1`. | `C:\\secrets\\prompt_orchestrator_windows_signing.pfx` |
| `WINDOWS_PFX_PASSWORD` | Password for the signing PFX. | `super-secret-password` |
| `WINDOWS_CERT_PFX_PATH` | Alternate PFX path name for CI/mac staging (maps to `WINDOWS_PFX_PATH`). | `~/secure_env/prompt_orchestrator_windows_signing.pfx` |
| `WINDOWS_CERT_PASSWORD_ENV` | Name of the env var holding the PFX password for `desktop/package_windows.ps1` (e.g., `WINDOWS_CERT_PASSWORD`). | `WINDOWS_CERT_PASSWORD` |
| `WINDOWS_CERT_PASSWORD` | Password value carried by the env named in `WINDOWS_CERT_PASSWORD_ENV`. | `demo-password` |
| `WINDOWS_TIMESTAMP_URL` | Optional timestamp URL for code signing (MSIX/EXE). | `http://timestamp.digicert.com` |
| `PO_PFX_PATH` / `PO_PFX_PASSWORD` | Legacy NSIS signing placeholders; prefer `WINDOWS_PFX_*`. | `C:\\secrets\\prompt_orchestrator_windows_signing.pfx` |

## Windows Store metadata

| Key | Description | Example |
| --- | ----------- | ------- |
| `WINDOWS_STORE_IDENTITY_NAME` | MSIX identity name for Microsoft Store submissions. | `PublisherName.PromptOrchestrator` |
| `WINDOWS_STORE_PUBLISHER` | Publisher string matching the store certificate/Partner Center publisher. | `CN=Publisher Name, O=Org, C=US` |
| `WINDOWS_STORE_VERSION` | MSIX version used for Store packages (default 1.0.0.0). | `1.0.0.0` |
| `WINDOWS_STORE_DISPLAY_NAME` | Optional override for display name in the MSIX manifest. | `Prompt Orchestrator` |
| `WINDOWS_STORE_PUBLISHER_DISPLAY_NAME` | Optional override for publisher display name in the MSIX manifest. | `Metacortex Studio` |
| `WINDOWS_STORE_DESCRIPTION` | Optional description for the MSIX manifest. | `Prompt Orchestrator Desktop App` |

## Automation / headless runner

| Key | Description | Example |
| --- | ----------- | ------- |
| `REPO_ROOT` | Override repository root for `run_po_cycle.sh`. | `/home/poadmin/tools/prompt_orchestrator` |
| `PO_REPO_ROOT` | Preferred repo root for the HTTP agent and runner. | `/home/poadmin/tools/prompt_orchestrator` |
| `PO_RUNNER_PATH` | Custom path to `run_po_cycle.sh` for the HTTP agent. | `/home/poadmin/tools/prompt_orchestrator/run_po_cycle.sh` |
| `PO_STATE_PATH` | Override path for `logs/run_po_cycle_state.json`. | `/home/poadmin/tools/prompt_orchestrator/logs/run_po_cycle_state.json` |
| `PO_LOG_PATH` | Override path for `logs/run_po_cycle.log`. | `/home/poadmin/tools/prompt_orchestrator/logs/run_po_cycle.log` |
| `PO_INTERVAL_PATH` | Path written by `/interval` endpoint for downstream timers. | `/home/poadmin/inbox_interval.conf` |
| `PO_AGENT_HOST` | Host binding for the HTTP agent (default `0.0.0.0`). | `127.0.0.1` |
| `PO_AGENT_PORT` | Port for the HTTP agent (default `8081`). | `8081` |
| `PO_LOG_TAIL` | Default log tail line count for `/logs` endpoint. | `200` |

## Fulfillment / email / distribution

| Key | Description | Example |
| --- | ----------- | ------- |
| `RESEND_API_KEY` | API key for transactional email delivery. | `re_live_example` |
| `GUMROAD_API_KEY` | API key for Gumroad uploads/fulfillment. | `gr_live_example` |
| `PROMPT_ORCH_GUMROAD_PRODUCT` | Gumroad product ID/slug for Prompt Orchestrator releases. | `prompt-orchestrator` |
| `PROMPT_ORCH_GUMROAD_FILE` | Path to the artifact uploaded to Gumroad. | `app_release/PromptOrchestrator.dmg` |

## Azure Foundry / Codex bridge

| Key | Description | Example |
| --- | ----------- | ------- |
| `CODEX_ENDPOINT_URL` | Base URL for the Azure Foundry/Codex gateway. | `https://codex.example.com/v1` |
| `CODEX_API_KEY_ENV` | Name of the env var that carries the Codex API token (keeps secret out of configs). | `AZURE_FOUNDRY_API_KEY` |
| `CODEX_MODEL_ID` | Model or deployment ID to target via the Codex bridge. | `gpt-4o` |

## Security notes

- Never commit real secret values to this repository.
- Real values live only in local `.env` files (outside VCS) or secure stores (CI/CD, keychain, credential manager).
- When introducing a new env var:
  - Add the **name** here,
  - Note which component uses it (desktop, backend, worker, packaging),
  - Keep actual values under `~/secure_env` or CI secrets.
