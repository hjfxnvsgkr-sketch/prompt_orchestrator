# Configuration Keys (names only, no secrets)

This file is the single source of truth for environment variable **names**. Keep actual values in `~/secure_env` or CI secrets; never commit real tokens here.

## Backend / CLI

| Key | Description | Example |
| --- | ----------- | ------- |
| `PO_BACKEND_URL` | Base URL for the Prompt Orchestrator backend (desktop, CLI, kiosk). | `https://api.example.com` |
| `PO_API_KEY` | Optional bearer/API key for authenticated backend calls. | `po_live_example` |
| `PO_HOST` | Host override for local worker smoke tests (`scripts/test_worker.py`). | `http://localhost:8060` |
| `PROMPT_ORCHESTRATOR_WEBHOOK_SECRET` | Shared secret for orchestrator webhook handler (backend). | `super-secret-token` |

## Web / kiosk / desktop app

| Key | Description | Example |
| --- | ----------- | ------- |
| `NEXT_PUBLIC_BACKEND_URL` | Backend URL baked into kiosk/web builds (public, no secrets). | `https://api.example.com` |
| `NEXT_PUBLIC_CORE_API` | Core API base for kiosk admin/checkout flows. | `https://api.example.com` |
| `NEXT_PUBLIC_SITE_URL` | Public site base used for checkout redirects. | `https://app.example.com` |
| `NEXT_PUBLIC_CHECKOUT_SUCCESS_URL` | Optional success redirect override for checkout pages. | `https://app.example.com/checkout/success` |
| `NEXT_PUBLIC_CHECKOUT_CANCEL_URL` | Optional cancel redirect override for checkout pages. | `https://app.example.com/checkout/cancel` |
| `PO_KIOSK_ORIGIN` | Allowed origin override for kiosk/webview loads. | `app://prompt-orchestrator` |
| `PROMPT_ORCHESTRATOR_VERSION` | Version string surfaced in health endpoints/desktop window title. | `0.0.0` |

## Workers / external AI connectors

These feed `jobs_worker.py` and the desktop worker control panel; leave unset if unused.

| Key | Description | Example |
| --- | ----------- | ------- |
| `LEONARDO_API_KEY` | Image generation API key. | `leonardo_demo_key` |
| `IMAGE_AI_ENDPOINT` | Image API base URL override. | `https://api.leonardo.ai/v1/generations` |
| `AUDIO_API_KEY` | Audio generation/transcription API key. | `audio_demo_key` |
| `AUDIO_API_ENDPOINT` | Audio API base URL override. | `https://api.audio.service/generate` |
| `ANIMATION_API_KEY` | Animation API key. | `animation_demo_key` |
| `ANIMATION_API_ENDPOINT` | Animation API base URL override. | `https://api.animation.service/generate` |
| `VIDEO_API_KEY` | Video generation API key. | `video_demo_key` |
| `VIDEO_API_ENDPOINT` | Video API base URL override. | `https://api.video.service/generate` |
| `DEFAULT_AI_KEY` | Fallback API key for the default route. | `default_demo_key` |
| `DEFAULT_AI_ENDPOINT` | Fallback endpoint for the default route. | `https://api.default.service/generate` |
| `PO_WORKER_LOG` | Optional log file path for workers. | `logs/worker.log` |

## OpenAI platform

| Key | Description | Example |
| --- | ----------- | ------- |
| `OPENAI_API_KEY` | OpenAI API key from the dashboard. | `sk-proj-example` |
| `OPENAI_ORG_ID` | Optional org ID when multiple orgs exist. | `org_123` |
| `OPENAI_PROJECT` | Optional project ID to scope API calls. | `proj_123` |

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
| `WINDOWS_CERT_PASSWORD_ENV` | Name of the env var holding the PFX password (e.g., `WINDOWS_PFX_PASSWORD`). | `WINDOWS_PFX_PASSWORD` |
| `WINDOWS_CERT_PASSWORD` | Optional password var when using `WINDOWS_CERT_PASSWORD_ENV`. | `demo-password` |
| `PO_PFX_PATH` / `PO_PFX_PASSWORD` | Legacy NSIS signing placeholders; prefer `WINDOWS_PFX_*`. | `C:\\secrets\\prompt_orchestrator_windows_signing.pfx` |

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
