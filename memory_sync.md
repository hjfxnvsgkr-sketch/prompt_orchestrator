# Memory Sync Notes

Use this file to explain any manual edits made to `memory.json` so the snapshot stays trustworthy.

## 2025-10-23T18:20Z Coordinator
- Applied initial snapshot matching the current task board and teammate updates.

## 2025-10-25T04:40Z Coordinator
- Refreshed memory.json with latest terminal owners, completed audio/localization milestones, and outstanding asks (interior layout exports, GPU QA run, HUD QA log).

## 2025-10-25T13:40Z Codex-Terminal-Backup
- Logged that interior layout exports landed, updated Terminal A/Backup summaries, and removed the resolved waiting item so remaining blockers are GPU QA screenshots + Terminal B HUD QA log.

## 2025-10-27T18:37Z Coordinator
- Updated memory.json to mark GPU QA screenshots captured, kept Terminal B HUD log outstanding, and added Terminal D automation ETA request to waiting list.

## 2025-10-28T13:45Z Coordinator
- Refreshed memory.json to confirm coordinator is active, track Terminal B HUD log + Terminal D automation ETA, and note pending Pika render import.

## 2025-10-28T14:11Z Coordinator
- Logged plaza layout update (Game1.cs) and active GPU VNC session so memory snapshot matches codex_status/group_chat.

## 2025-10-28T14:49Z Coordinator_GPU
- Documented GPU exterior sprint rules (Coordinator_GPU approval, targeted structures, prompt / output paths, runlog requirements) so memory snapshot aligns with new policy.

## 2025-10-28T15:21Z Coordinator
- Updated memory.json after disabling exterior animals by default (FARM_ENABLE_ANIMALS toggle) and noting plaza reference rebuild request.

## 2025-10-28T16:27Z Coordinator
- Logged prompt_batcher CLI addition + GPU queue request so memory matches codex_status/group_chat.

## 2025-10-28T17:01Z Coordinator_GPU
- Updated memory snapshot after delivering queue streaming/dry-run/text export/meta injection features in prompt_batcher.

## 2025-10-28T18:32Z Coordinator
- Logged Codex chat bridge addition (tools/codex_chat/) so memory and status reflect the new messaging service.

## 2025-10-28T19:00Z Coordinator
- Added Prompt Orchestrator MVP (tools/prompt_orchestrator/) context after updating memory.json.

## 2025-10-28T19:25Z Coordinator
- Logged Codex assistant CLI (tools/codex_assistant/) in memory snapshot.

## 2025-10-29T12:49Z Coordinator
- Recorded Prompt Orchestrator bulk upload endpoints and CLI flag.

## 2025-10-29T13:30Z Coordinator
- Added kiosk UI + assistant launchers to memory snapshot.

## 2025-11-02T17:50Z Coordinator
- Refreshed memory.json timestamp and coordinator summary to note the kiosk regression fix and Expo shell TypeScript cleanup so the shared snapshot matches codex_status.

## 2025-11-04T09:45Z Coordinator
- Updated memory.json after launching Ko-fi/Gumroad cashflow streams and standing up the Next.js kiosk web app (`Projects/prompt-orchestrator-kiosk-web`), including new summaries and notes so all terminals point to the build path.

## 2025-11-05T23:09Z Coordinator
- Logged Playwright-based kiosk screenshot pipeline and the `/api/licenses/verify` stub so memory.json calls out the new tooling alongside the cashflow updates.

## 2025-11-02T18:45Z Codex-Terminal
- Updated memory.json + docs to capture Render Farm Command Center ilerlemesi (async Core API persistence, scheduler state, PWA/Capacitor hazırlıkları) ve oluşturulan durum raporlarını (`docs/progress/2025-11-02-summary.md`, `docs/status-update.md`, `docs/mobile-distribution.md`).

## 2025-11-02T19:12Z Codex-Terminal
- Refreshed memory snapshot after Prompt QA Analyzer CLI/dokümantasyon güncellemesi (`docs/status_report.md`, config schema export, include/exclude filtreleri) böylece kayıtlar codex_status ve group_chat ile uyumlu.

## 2025-11-02T19:20Z Codex-Terminal
- Memory güncellendi: Render Moodboard Builder paylaşım/eksport iterasyonu, Supabase storage upload hattı, dashboard kota banner’ı ve toast sistemi eklendi; `codex_status.md`, `coordination/group_chat.md` ve `docs/status_report.md` kayıtlarıyla eşleştirildi.

## 2025-11-02T19:45Z Codex-Terminal
- Memory snapshot’ı Playwright tabanlı PDF export ve bcrypt parola doğrulamasıyla güncellendi; status/report/log dosyaları senkron, bekleyen maddeler Prompt Orchestrator API entegrasyonu + Supabase prod ayarları olarak işaretlendi.

## 2025-11-02T18:55Z Master Snapshot

### Overall Focus
- Build the MetaCortex "AI empire" holding: short-term cashflow feeds long-term products.
- Revenue rule: keep **11%** personal buffer, reinvest **89%** each month to accelerate growth.
- Quick cash streams already live: Ko-fi supporter tier, Farm Exteriors prompt pack, Status Concierge service, paid Office Hours. Presales + beta bundles launch next.

### Product Tracks & Status
1. **Prompt Orchestrator App**
   - ✅ PyWebView desktop kiosk, DMG packaging, Windows/Linux scripts, licensing UI stub, icon pipeline docs.
   - ⚠️ Next.js kiosk build blocked by missing `app/globals.css`; real licensing backend + Supabase keys still TODO; placeholder icon set must be replaced.
   - 📌 Upcoming: notarization/signing, Stripe/LemonSqueezy paywall, API integration, marketing assets.
2. **Creator Suite**
   - ✅ Prompt Journal, Snippet Manager, dashboard/moodboard scaffolds, implementation plan & docs.
   - ⚠️ Needs production Supabase, sync layer, mobile parity, licensing & onboarding flows.
3. **Prompt Marketplace**
   - ✅ Architecture/backlog, referral & onboarding plan, progress logs.
   - ⚠️ Awaiting creator content, payment hooks, concierge automation.
4. **Render Farm Command Center**
   - ✅ Scheduler persistence, PWA/Capacitor prep, documentation.
   - ⚠️ Requires real Orchestrator API bridge, Supabase production setup, push notifications, GPU pipeline once card resets.
5. **Prompt QA Analyzer** – CLI filters & config schema shipped; integration with licensing/GPT backend pending.
6. **Render Moodboard Builder** – Sharing/export toasts, storage demo complete; PDF export & hashed share keys still open.
7. **Animatrix Studio** – Planned; GPU budget reserved after other launches.

### Financial / Ops
- 1,111 € launch budget prepped; 4,000 € month-1 revenue target with 89% reinvest plan. 3/6/12/24‑month projections documented.
- Offshore Plan C (Belize IBC + Caye International Bank) drafted; waiting for revenue spike to trigger KYC, bank reference, business plan email.

### Immediate Next Actions
1. Fix Next.js kiosk `globals.css` import and retake screenshots.
2. Wire Supabase/Stripe auth for desktop + web apps; replace placeholder icons via design.
3. Finalize pricing copy & landing for pre-sales (Creator Suite + Orchestrator bundles).
4. Gather KYC docs + bank reference ahead of Belize offshore setup.
5. Prepare marketing cadence: supporter updates, prompt pack promos, beta invitations.

### Blockers / Risks
- Licensing backend & payment gateway not yet implemented.
- Design assets (final icon sets, marketing visuals) pending.
- Supabase production credentials unavailable until ops approves.
- GPU-intensive features (Command Center, Animatrix) wait for card reset.

### Reminders
- Keep coordination files updated on every commit.
- When new broadcast lands, all terminals should acknowledge to avoid stale context.

## 2025-11-03T18:01Z Coordinator_GPU
- `coordination/terminal_overview.md` dosyasına 12 terminalin tamamı için hızlı başvuru matrisi eklendi; her satır son güncellemeyi, sıradaki işleri ve referans dosyaları listeliyor.
- Kiosk `globals.css` ve lisans backend blokajları çözülür çözülmez ilgili satırları güncelleyin; yeni ilerlemelerde matrix’i güncel tutmak ortak sorumluluk.

## 2025-11-16T04:55Z Coordinator
FACT: Secure env root directory is /Users/metacortex/secure_env on the Metacortex Mac.
DECISION: All real secrets and production .env files live only under ~/secure_env and are never committed to any git repository. Repos only contain placeholder-based env templates with values filled from ~/secure_env/production.env.

## 2025-11-24T03:30Z Coordinator
DECISION: After macOS App Store submission, ship a Windows 10/11 build of Prompt Orchestrator. Plan lives in docs/prompt_orchestrator/windows_build_plan.md (PyInstaller + WebView2, signtool signing, WiX/NSIS installer, env at %PROGRAMDATA% or alongside exe). Cert and signing steps will be coordinated with ops.

## 2025-11-24T05:39Z Prompt Orchestrator Windows Ops
NOTE: Windows code-signing cert should live in `~/secure_env/prompt_orchestrator_windows_signing.pfx` on the ops Mac and be copied to the runner at `C:\secrets\prompt_orchestrator_windows_signing.pfx`. Password stored as `WINDOWS_PFX_PASSWORD` inside `~/secure_env/production.env` (never committed); runner labeled `self-hosted, windows, prompt-orchestrator`.

## 2025-11-03T18:25Z Coordinator
- GPU hâlâ kilitliyken kısa vadeli nakit için Ko-fi üyeliği, Gumroad prompt paketi ve concierge/office hours tekliflerini önceliklendiren planı `docs/revenue/cashflow_action_plan_2025-11-03.md` dosyasında topladı.
- Plan, golden_strategy dokusuyla uyumlu; Ko-fi yayımlama, Gumroad kuponu, concierge checkout linki, office hours takvimi gibi adımlar net olarak listelendi. Satış elde edince `reports/revenue_2025.csv` ve Ko-fi DM’leri güncellenecek.

## 2025-11-08T10:24Z Coordinator_GPU
- Farm Studio → Prompt Orchestrator köprüsü tamam: `scripts/import_creator_scene.py` + `mcx_ops.py orchestrator import-scene` komutu sahneleri müşterinin `scenes/` klasörüne kopyalayıp `notes/scene_import_log.md` dosyasına log yazıyor; onboarding script’i varsayılan olarak `scenes/` klasörü açıyor, Quickstart dokümanı güncellendi. `tools/farm_studio/scripts/package_creator_kit.sh v1` ile `dist/farm_creator_kit_v1.zip` hazırlanıyor.

## 2025-11-14T20:45Z Coordinator
- License verification backend Supabase’e bağlandı: `Projects/prompt-orchestrator-kiosk-web/src/app/api/licenses/verify/route.ts` `supabase/migrations/0003_license_tables.sql` ile oluşturulan `licenses`/`license_activations` tablolarını kullanıyor (env: `LICENSE_SUPABASE_URL`, `LICENSE_SUPABASE_SERVICE_KEY`); env yoksa stub registry fallback.

## 2025-11-04T15:20Z Codex-Terminal (Prompt Orchestrator Backend)
- `/jobs` endpoint’i şimdi tek/çok satırlı ya da dizi promptları ayrı işlere bölüyor; heuristikle `modality`/`route` set ediliyor. `jobs/claim` route filtresi alıyor, macOS/Linux `jobs_worker.py` dış servis köprüsü sırayla gönderim yapıyor; `scripts/test_worker.py` dry-run testi var. README ve tooling index güncellendi. Env: `LEONARDO_API_KEY`, `AUDIO_API_KEY`, `DEFAULT_AI_KEY`, opsiyonel endpoint URL’leri.

## 2025-11-02T19:05Z Optimal Focus Snapshot

### Profit-First Focus
- **Primary monetization:** Launch combined Creator Suite + Prompt Orchestrator pre-sale (lifetime offer only pre-launch, then subscriptions). Highest near-term cash vs effort.
- **Secondary feeders:** Keep Ko-fi supporter tier, prompt pack, Status Concierge, Office Hours running to fund ads.
- **Defer** heavy GPU projects (Command Center, Animatrix) until credit reset – only maintain docs.

### Immediate Execution Plan
1. **Ship web/desktop beta**
   - ✅ Fixed missing `app/globals.css`; Next.js kiosk runs. 
   - [ ] Configure Supabase production project & env vars.
   - [ ] Implement Stripe/Lemon Squeezy billing + licensing backend (per `license_verification_stub.md`).
   - [ ] Replace placeholder icon set (designer). 
   - [ ] Package DMG + Electron/Tauri builds, notarize macOS.
2. **Pre-sale launch assets**
   - Create landing page copy, pricing tables, FAQ (docs ready – finalize & publish).
   - Record demo video (Creator Suite + Orchestrator workflows).

## 2025-12-17T17:38Z Desktop Coordinator
FACT: App Store screenshot prep lives at `scripts/prepare_macos_appstore_screenshots.sh` (16:10 crop/resample + zip).
FACT: Default workflow uses raw screenshots from `~/Desktop/PO_AppStore_RAW` and outputs to `app_release/submissions/macos/v<version>_<timestamp>/screenshots_macos_2880x1800`.

## 2025-12-17T18:30Z macOS Packaging Engineer
FACT: MAS packaging injects application/team identifiers from the provisioning profile into entitlements to satisfy TestFlight (error 90886).

## 2025-12-17T18:39Z macOS Packaging Engineer
FACT: macOS App Store reupload uses CFBundleShortVersionString 0.0.9 with CFBundleVersion 0.0.10 to satisfy duplicate bundle version checks.

## 2025-12-17T20:00Z Desktop Coordinator
FACT: App Store Connect submission for macOS 0.0.9 (0.0.10) is in "Waiting for Review" after metadata and screenshots upload.
   - Build email sequence & Ko-fi/Prompt Pack cross-promos.
3. **Marketing spend**
   - Allocate €1,111: 250 ads, 200 design/video, 150 referral bonuses, rest to infra.
   - Kick off support-tier updates + social drip (Instagram, Ko-fi posts).
4. **Offshore preparation**
   - Collect bank reference + KYC docs now so Belize IBC can be filed immediately when pre-sale cash lands.

### Active vs Pending Summary
- **Active development:** Creator Suite core, Prompt Orchestrator app, Marketplace scaffolding.
- **Pending high-impact tasks:** Supabase prod setup, payment/licensing integration, marketing production, icon design.
- **Risk watch:** Designer bandwidth, payment gateway approval, GPU availability mid-Nov.

### Instructions to All Terminals
- Prioritize tasks above; log progress in coordination files.
- Acknowledge new snapshot in broadcast to avoid stale context.
DECISION: Resend email delivery is blocked until metacortexstudio.app is verified in Resend and a prod API key with verified domain is used. Manual fulfillment
tests remain in-progress pending verification.

## 2025-11-24T20:30Z Coordinator
- DECISION: Role/permission lanes are codified in `coordination/role_access_matrix.md`; each lane has explicit read/write scopes and staging paths. Cross-lane edits must be announced in `coordination/group_chat.md` before touching shared files.
- FACT: Staging pattern is `staging/<area>-<task>` for experiments/logs/artifacts; real secrets stay only under `~/secure_env` and Windows signing material stays on the runner (`C:\\secrets\\prompt_orchestrator_windows_signing.pfx` with `WINDOWS_PFX_PASSWORD`).

## 2025-11-24T22:58Z Coordinator
- FACT: Conversations with the human stay in Turkish; all repo code, docs, configs, and UI/product strings remain in English.
- DECISION: The master coordinator drives multi-agent lanes per `coordination/role_access_matrix.md`; use staging to avoid collisions, announce any cross-lane edits in `coordination/group_chat.md`, and only raise "👉 HUMAN ACTION NEEDED" for new terminals, secrets/2FA, or OS-level/system changes.

## 2025-11-24T23:07Z Coordinator

## 2025-12-21T18:10Z Desktop Coordinator
FACT: The current macOS build is a one-time purchase covering visual + audio; video/animation are not included in the core license.
FACT: Backend now has a simple plan/entitlement layer (PO_PLAN, PO_ALLOW_VIDEO, PO_ALLOW_ANIMATION) used to gate video/animation modalities.
DECISION: Video and animation workloads will only be available to users on a separate plan; core customers retain lifetime access to visual and audio.

## 2025-12-21T18:46Z Desktop Coordinator
FACT: providers.py is the canonical shared provider helper module under src/prompt_orchestrator; sample manifests are tracked as jobs_manifest.json/csv and replace example_manifest.*.
FACT: Runtime artifacts (queue_state_windows.json, kiosk/index.backup-*.html, local logs) remain intentionally untracked.
DECISION: v2 uses the providers module and jobs_manifest.* format as the baseline for future video/animation provider integrations.

## 2025-12-21T19:47Z Desktop Coordinator
FACT: Image pipeline now uses src/prompt_orchestrator/providers.py; if IMAGE_API_KEY or OPENAI_API_KEY is set, visual jobs call a real HTTP image provider and write preview.png, otherwise a local stub is used.
FACT: Worker Control now passes Image API Key / Endpoint to worker env as IMAGE_API_KEY / IMAGE_AI_ENDPOINT without writing them to disk.
DECISION: OpenAI Images-style JSON schema is the default expectation for the primary image provider; other providers may be added later behind the same abstraction.
- FACT: Windows client lives under `windows/` (README, docs, codex_status_windows.md, app/PromptOrchestrator.App + PromptOrchestrator.Core). WinUI 3/WPF UI uses backend APIs only; no Stripe/Resend secrets on client.
- FACT: Production config for Windows stays at `~/secure_env/prompt_orchestrator/windows/appsettings.Production.json`; repo carries templates only (e.g., api.local.properties.example).

## 2025-11-27T10:18Z Desktop Coordinator
- FACT: Imported historical coordination/docs from `/Users/metacortex` into repo: coordination/group_chat.md, coordination/memory_sync.md, docs/prompt_orchestrator/{status_summary_2025-11-02.md,productization_backlog.md,web_distribution.md,license_verification_stub.md}, docs/RenderMoodboardBuilder.md, docs/status_report.md, docs/progress/2025-11-02-summary.md, docs/implementation-plan.md, docs/mobile-distribution.md, docs/status-update.md, frontend/README.md, codex_status.md.
- DECISION: Repo now holds a synchronized snapshot of external history; future updates should edit repo copies and, if needed for other terminals, mirror back to `/Users/metacortex` after logging changes in `group_chat.md`.

## 2025-11-27T10:30Z Desktop Coordinator
- FACT: Added public GET `/` and `/health` endpoints in `server.py` (no auth, version sourced from `PROMPT_ORCHESTRATOR_VERSION` or package metadata) for macOS demo stability.
- DECISION: Backend smoke test lives at `desktop/smoke_test_backend.py` using FastAPI `TestClient` with a temp queue; run via `python3 desktop/smoke_test_backend.py` before recordings.

## 2025-11-27T12:05Z Desktop Coordinator
- FACT: Added App Store demo script to `docs/demo_video.md` (macOS flow: launch .app, set API to localhost:8060, start worker, submit visual prompts, show queue states, optional /health).

## 2025-12-10T05:50Z Desktop Coordinator
- FACT: Prompt Orchestrator desktop backend still at http://127.0.0.1:8060; Worker Control must point to this URL.
- FACT: Writable roots: ~/Downloads/PromptOrchestrator/{output,logs,data,presets}; queue_state.json under data; jobs_worker.log under logs; outputs per job under output/<job_id>/.
- FACT: Image pipeline now strips endpoints to avoid trailing-space %20 bugs; POSTs to https://api.openai.com/v1/images/generations with model gpt-image-1, and falls back to model dall-e-3 on failure. Audio pipeline uses ElevenLabs TTS endpoint with xi-api-key.
- FACT: Output files: visual -> preview.png; audio -> audio.mp3; error.txt written on provider failure.
- DECISION: Keep response_format out of gpt-image-1 calls (default b64_json). On error, fallback POST to dall-e-3 with response_format=b64_json; strip() all image endpoint strings before use.
- DECISION: Active macOS app copy lives in /Applications (or ~/Applications for dev); archive/dist copies moved to archive_builds/spotlight_cleanup to avoid Spotlight duplicates.

## 2025-11-30T18:50Z Desktop Coordinator
- FACT: Real provider handling lives in `jobs_worker.py` and `src/prompt_orchestrator/pipeline.py`; there is no `src/tools/prompt_orchestrator` path.
- FACT: Users can enable OpenAI output via Worker Control by setting modalities to `visual,audio`, pasting `OPENAI_API_KEY` into Image/Audio key fields, leaving endpoints blank, and running jobs to write real `preview.png` / `audio.<format>` under `samples/output/<job_id>/`. Missing keys fall back to stub outputs.
- DECISION: Docs should reflect the actual paths and the fact that real provider support is already wired; no extra code changes are needed beyond supplying keys.

## 2025-11-30T19:20Z Desktop Coordinator
- FACT: ProviderConfig + rendering lives in `src/prompt_orchestrator/providers.py` and is used by both `pipeline.py` and `jobs_worker.py`. `PO_REAL_PROVIDERS=0` keeps offline stub mode (blue `preview.png` + `audio_stub.txt`), `PO_REAL_PROVIDERS=1` enables real providers with stub fallback on errors.
- FACT: Worker Control now exports `IMAGE_API_KEY`/`AUDIO_API_KEY` (+ endpoints) to the worker env and auto-sets `PO_REAL_PROVIDERS=1` when a key is provided; keys are not persisted to disk or logs.
- DECISION: Default providers are OpenAI images/TTS; ElevenLabs hooks are optional via Audio Endpoint/key. Output remains under `samples/output/<job_id>/` with real `preview.png` and `audio.<format>` when keys are present.
- FACT: Documented support placeholders and “no in-app purchase; web-only payments” in `docs/app_store_support.md`.
- FACT: Clarified macOS dev backend command (`python3 server.py` on 8060) in `desktop/README_desktop.md`; Windows-first 8070 command is optional via PYTHONPATH note.
- FACT: Jobs now normalize modality server-side; incoming "auto"/empty values are classified to `visual` or `audio` and never stored as "auto". Queue loading and worker processing also normalize, preventing jobs from being skipped due to modality filters.
- DECISION: Classifier now defaults to `visual` when unsure and only returns `visual` or `audio`; pipeline and worker use the shared classifier to keep modalities consistent.
- FACT: Added heuristic classifier (visual/audio) under `src/prompt_orchestrator/classifier.py`; tests cover expected prompts (TTS scripts → audio, art/UI prompts → visual). Auto modality is eliminated across server/queue/worker; tests pass.

## 2025-11-27T12:45Z Desktop Coordinator
- FACT: Synced Store/infra docs from terminal notes into repo: `docs/app_store_support.md` (App Review notes + placeholders), `docs/support_landing.md` (public support stub), `docs/config_keys.md` (backend/worker/Apple/Windows env names), `docs/azure_infra_prompt_orchestrator.md` (dev/test Azure layout).
- DECISION: Keep example.com placeholders until real support/privacy URLs are confirmed; add actual values only via placeholders in repo and real secrets in `~/secure_env`.

## 2025-11-27T17:51Z PipelineCLIEngineer
- FACT: Added `sync_from_remote.sh` (auto-stash including untracked, fetch, rebase onto origin/<current-branch>, optional smoke test via `desktop/smoke_test_backend.py` with `.venv` activation).
- DECISION: LaunchAgent sample `docs/examples/com.metacortex.po-sync.plist` (1h interval) and `docs/mac_sync_tunnel.md` are the canonical macOS sync path; hosts should adjust log paths under `~/Library/Logs/po-sync*.log`.

## 2025-11-27T17:57Z PipelineCLIEngineer
- FACT: Typer CLI now accepts `--state-path`/`--output-root`/`--manifest-dir`/`--log-path` and adds `export-manifest`; tests cover Typer + legacy CLIs in `tests/test_cli_commands.py` and `tests/test_legacy_clis.py` (docs in `docs/cli_testing.md`).
- DECISION: macOS (8060) and Windows (8070) CLI golden paths are documented in `desktop/README_desktop.md`; legacy argparse CLIs now show defaults for clearer `--help`.

## 2025-11-27T23:46Z Desktop Coordinator
- FACT: Added headless sync runner `run_po_cycle.sh` (defaults to `/home/poadmin/tools/prompt_orchestrator`, auto-stash/fetch/rebase, optional `.venv` + `desktop/smoke_test_backend.py`); logs to `logs/run_po_cycle.log` and writes state to `logs/run_po_cycle_state.json`.
- FACT: `run_po_cycle_state.json` stores `last_run`, `exit_code`, `status`, `smoke`, `branch`, `had_updates`, `last_commit`, `last_message` for consumption by automation/agents.
- DECISION: HTTP sync agent lives at `automation/po_http_agent.py` exposing `/run`, `/interval`, `/status`, `/logs`; `/interval` writes to `/home/poadmin/inbox_interval.conf` and all paths are configurable via env (`PO_REPO_ROOT`, `PO_RUNNER_PATH`, `PO_AGENT_PORT`, `PO_INTERVAL_PATH`, `PO_LOG_PATH`, `PO_STATE_PATH`, `PO_LOG_TAIL`).
- DECISION: Systemd templates under `automation/systemd/po-http-agent.service` and `automation/systemd/po-http-agent.timer` run the agent under `.venv` as `poadmin` with journald logging (`journalctl -u po-http-agent.service`).

## 2025-11-28T17:05Z PipelineCLIEngineer
- FACT: `run_po_cycle.sh` now logs dirty working trees without auto-stashing, fetches origin, and skips pull/rebase when dirty. Clean trees still fetch/compare/rebase and run the optional smoke test (smoke failures warn only). State/logs remain at `logs/run_po_cycle_state.json` and `logs/run_po_cycle.log`.
- FACT: `automation/po_http_agent.py` now binds to `127.0.0.1:8090`, exposes `/run` (success/exit_code/short_message), `/interval` (writes `/home/poadmin/inbox_interval.conf`), `/status`, `/logs` (default 100 lines), and wraps `run_po_cycle.sh`.
- FACT: systemd templates updated at `automation/systemd/po-http-agent.service` and `.timer` (ExecStart uses `.venv`, timer fires every 300s). HUMAN ACTION: `sudo install -m 644 automation/systemd/po-http-agent.* /etc/systemd/system && sudo systemctl daemon-reload && sudo systemctl enable --now po-http-agent.service po-http-agent.timer` to run via systemd.

## 2025-11-28 Config/Keys
- FACT: macOS packaging/notarization reads signing vars from the shell; `desktop/run_notary_wait.sh` sources `~/secure_env/production.env` for `CODESIGN_IDENTITY`, optional `CODESIGN_ENTITLEMENTS`, and `NOTARY_APPLE_ID`/`NOTARY_TEAM_ID`/`NOTARY_APP_SPECIFIC_PW`.
- FACT: Windows packaging (`desktop/package_windows.ps1`) signs when `WINDOWS_PFX_PATH` + `WINDOWS_PFX_PASSWORD` (or `WINDOWS_CERT_*` aliases) are set; demo template `.env.windows.example` sits at the repo root and can be copied to `desktop/dist/PromptOrchestrator/.env` or pulled via `-EmbedEnv` from `~/secure_env/production.env`.
- FACT: Backend/CLI/desktop app flows require the backend group (`PO_BACKEND_URL` + optional `PO_API_KEY`); workers additionally need provider keys/endpoints when calling external AI (`LEONARDO_API_KEY`, `AUDIO_API_KEY`, `DEFAULT_AI_KEY` with `IMAGE_AI_ENDPOINT`/`AUDIO_API_ENDPOINT`/`DEFAULT_AI_ENDPOINT`).
- FACT: Workflow gates: macOS signing needs the codesign + notary set; Windows signing needs the PFX pair; license verification requires `LICENSE_SUPABASE_URL` + `LICENSE_SUPABASE_SERVICE_KEY`; Stripe checkout/webhook flows require `STRIPE_PUBLISHABLE_KEY` plus `STRIPE_PRICE_*` IDs and `STRIPE_WEBHOOK_SECRET`.

## 2025-12-05 Desktop Coordinator
- FACT: App Store URL inventory now lives in `docs/app_store_support.md` with Support/Marketing/Privacy/CDN rows and a ready-to-paste support page stub pointing to `https://metacortexstudio.app/support`; demo video link is tracked in `docs/demo_video.md` for App Review.
- FACT: Worker docs and env keys are provider-agnostic (`IMAGE_API_KEY`/`IMAGE_API_ENDPOINT`, `AUDIO_API_KEY`/`AUDIO_API_ENDPOINT`, optional `IMAGE_PROVIDER_NAME`/`AUDIO_PROVIDER_NAME`). README + desktop README call out “bring your own provider” with OpenAI/ElevenLabs only as examples; `.env.windows.example` updated to the same pattern.
- FACT: jobs_worker default placeholder endpoints now use `api.example.com` patterns to avoid hitting stray domains; support landing copy updated to metacortexstudio.app URLs with a privacy page verification note.
- DECISION: macOS bundle version is set to 0.0.6 via `PromptOrchestrator.spec` (`CFBundleShortVersionString`/`CFBundleVersion`) and `build_app.sh` now consumes the spec so versioning carries through; set `PROMPT_ORCHESTRATOR_VERSION=0.0.6` in env for About/health endpoints during packaging.

## 2025-12-05 macOS Packaging
- FACT: macOS 0.0.6 build produced via `./build_app.sh`; Info.plist ends with CFBundleShortVersionString=0.0.6 and CFBundleVersion=0.0.7. LSApplicationCategoryType=public.app-category.productivity and LSMinimumSystemVersion=12.0 added during MAS packaging.
- FACT: DMG created at `desktop/dist/PromptOrchestrator.dmg` (unsigned unless CODESIGN_IDENTITY provided to package_dmg.sh).
- FACT: MAS installer built at `desktop/dist/PromptOrchestrator-MAS.pkg` signed with installer cert `3rd Party Mac Developer Installer: Umut Gulsen (B2ACRK58QR)`; productbuild warns arm64-only binary and missing 1024x1024 icon extraction but completes. Min OS 12.0.
- FACT: Bundle identifier aligned to App Store record: `com.metacortexstudio.PromptOrchestrator` (in PromptOrchestrator.spec and Info.plist). Rebuild produced matching CFBundleIdentifier.

## 2025-12-05T17:55Z Desktop Coordinator
- DECISION (superseded by 0.0.9 on 2025-12-08): macOS marketing/build version is 0.0.8 (CFBundleShortVersionString/CFBundleVersion) via `PromptOrchestrator.spec`; packaging examples set `PROMPT_ORCHESTRATOR_VERSION=0.0.8`.
- FACT (superseded by 0.0.9 entry on 2025-12-08): `desktop/build_mas_pkg.sh` regenerates Assets.car from `assets/AppIcon1024.png` (fails if missing), ensures `CFBundleIconName=AppIcon`, auto-detects the MAS provisioning profile from `PROVISION_PROFILE`/`MAS_PROVISION_PROFILE` or the local Library/Downloads folders, embeds it as `embedded.provisionprofile`, clears quarantine, and resigns with sandbox entitlements aligned to B2ACRK58QR (team/app IDs + keychain group). The MAS pkg at `desktop/dist/PromptOrchestrator-MAS.pkg` contains both Assets.car and the embedded profile (verified via pkgutil/cpio; CFBundleShortVersionString/CFBundleVersion=0.0.8).

## 2025-12-07 Desktop Coordinator
- FACT: Support/FAQ site is live at https://metacortex-support.pages.dev with current macOS FAQ content; local snapshot remains in `~/metacortex_support_site/index.html` and the deployment zip `metacortex_support_site_20251205_210029.zip` for Cloudflare Pages uploads.

## 2025-12-07T14:45Z Windows Packaging Engineer
DECISION: Canonical Windows packaging command (repo root) is `pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv [-SkipSign]`; outputs land in `desktop/dist/windows/PromptOrchestrator` plus `desktop/dist/windows/PromptOrchestrator-windows.zip`, and `-EmbedEnv` copies `~/secure_env/production.env` into `.env` beside the exe. Windows desktop serves on `http://localhost:8070` by default; macOS stays on 8060.
FACT: Windows signing now prefers `WINDOWS_CERT_PFX_PATH` and the password env named by `WINDOWS_CERT_PASSWORD_ENV` (e.g., `WINDOWS_CERT_PASSWORD`); `WINDOWS_PFX_PATH`/`WINDOWS_PFX_PASSWORD` remain supported as legacy fallbacks only.

## 2025-12-07T15:10Z Windows Packaging Engineer
FACT: `kiosk/index.html` is the canonical desktop UI for macOS and Windows; Worker Control V4 now defaults to `http://localhost:8070` on Windows (`http://localhost:8060` on macOS), masks API keys, and exposes Save/Start/Stop hooks via `window.PO_WORKER_CONTROL_V4` (pywebview bridge).
DECISION: `desktop/package_windows.ps1` remains the single Windows entrypoint, producing `desktop/dist/windows/PromptOrchestrator` and `desktop/dist/windows/PromptOrchestrator-windows.zip`; canonical command is `pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv [-SkipSign]` with signing driven by `WINDOWS_CERT_PFX_PATH` + `WINDOWS_CERT_PASSWORD_ENV`. Sync to win-dev-01 via `PromptOrchestrator-repo-windows-sync.zip` then rebuild from `tools/prompt_orchestrator`.

## 2025-12-07T16:15Z Windows Store Packaging Engineer
FACT: Added `desktop/package_windows_store.ps1` to build/sign a Microsoft Store MSIX from the existing exe dist; it packs `desktop/dist/windows_store/PromptOrchestrator.msix` after generating AppxManifest.xml from `WINDOWS_STORE_*` envs and signs via `WINDOWS_CERT_PFX_PATH` + `WINDOWS_CERT_PASSWORD_ENV` (timestamp defaults to http://timestamp.digicert.com).
DECISION: Normal side-load builds stay on `desktop/package_windows.ps1`; Store packaging is a separate post-step via `desktop/package_windows_store.ps1` on win-dev-01 after syncing the repo zip and running the exe build.

## 2025-12-08T00:00Z Windows Store Packaging Engineer
FACT: MSIX manifest logos now use PNG assets (`assets/AppIcon1024.png` for Logo/Square150x150/Square44x44) and the packager copies/validates that file inside the staging folder to satisfy makeappx.
FACT: `desktop/package_windows_store.ps1` now reads the signing password from the env named by `WINDOWS_CERT_PASSWORD_ENV` (with `WINDOWS_CERT_PFX_PATH` for the PFX) and leaves the MSIX unsigned with a warning if either is missing.

## 2025-12-08T23:11Z Desktop Coordinator
DECISION: macOS marketing/build version raised to 0.0.9 in PromptOrchestrator.spec; build_app.sh pins python3.11 (falls back to python3) to avoid macOS 26.1 stdlib signature failures seen with python3.14 builds.
FACT: Worker launch now uses a `--worker-bootstrap` mode in desktop/main.py so the packaged app can start jobs_worker without a separate interpreter; PromptOrchestrator.spec bundles jobs_worker as a hidden import; PO_REAL_PROVIDERS defaults to 0 unless provider keys are supplied; default/animation/video routes fall back to stub IDs when API keys/endpoints are missing or fail.
FACT: desktop/entitlements.plist trimmed to sandbox + network client + user-selected read-write; removed explicit app/team identifiers and keychain groups. MAS packaging still embeds the provisioning profile for com.metacortexstudio.PromptOrchestrator and resigns with sandbox entitlements.
FACT: Apple review (macOS 26.1) reported 0.0.8 exiting after “Save & Start Worker”; response sent noting a Python 3.11 rebuild + stubbed worker flow, no in-app purchases (Stripe web checkout only), support URL https://metacortex-support.pages.dev, and user-supplied provider API keys in Worker Control.

## 2025-12-09 Desktop Coordinator
- FACT: Video/animation support is fully removed; classifier/jobs_worker only accept `visual`/`audio` routes and fallback stubs when provider keys/endpoints are missing.
- FACT: Worker Control UI now has a single API URL field (worker section only), no JSON/JSONL upload card, and no worker ID/modality inputs; placeholders no longer point to example.com, and context menus/autofill are disabled on API/key/endpoint fields.
- FACT: start_worker payload is limited to API URL + image/audio keys/endpoints; worker_id/modalities/routes are hard-coded inside desktop/main.py to `desktop-worker` + `visual,audio`.
- FACT: Rebuilt macOS 0.0.9 with python3.11 after UI simplification; dist/PromptOrchestrator.app copied to /Applications/PromptOrchestrator.app. Old dist artifacts archived at archive_builds/20251209-021145-ui-slim; legacy /Applications backups remain until removed with admin rights.
- FACT: UI polish: Submit button aligned with inputs; Audio API key placeholder now “(hidden)” to signal required secret. Rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app accordingly.
- FACT: Submit Prompt button now stretches to match input row height for clean alignment; rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app with the latest kiosk layout.
- FACT: Prompt textarea placeholder now guides “Each line is one prompt. Use new lines between prompts.” to make multi-line separation explicit; rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app.
- FACT: Footer copy changed to “Prompt Orchestrator Kiosk — desktop helper” (removed “offline-friendly” wording). Rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app.
- FACT: Backend now serves `/` with status JSON (message + /health hint) to avoid “Not Found” on root; rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app.
- FACT: Worker default output path moved to `~/Downloads/PromptOrchestrator/output` via jobs_worker OUTPUT_ROOT to guarantee writeable location inside the packaged app; rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app.
- FACT: PromptPipeline now also defaults PO_OUTPUT_ROOT to `~/Downloads/PromptOrchestrator/output` so pipeline/offline runs save outside the app bundle; rebuilt 0.0.9 and refreshed /Applications/PromptOrchestrator.app.
- FACT: Desktop UI clears the red banner after successful /jobs fetch and shows “Loaded … jobs.”; errors only reflect the last failed fetch. API base comes from Worker Control and is expected to be http://127.0.0.1:8060 on macOS.
- DECISION: Runtime data/log/presets/samples default to `~/Downloads/PromptOrchestrator` via PO_DATA_ROOT/PO_LOG_DIR/PO_SAMPLES_DIR to avoid /Applications write permissions; packaged app should be run from user-writable location if /Applications copy fails.

## 2025-12-10T08:10Z Desktop Coordinator
- FACT: Provider endpoints read `IMAGE_AI_ENDPOINT`/`IMAGE_API_ENDPOINT` and `AUDIO_API_ENDPOINT` (aliases: `IMAGE_ENDPOINT`/`AUDIO_ENDPOINT`); provider calls require both key + endpoint (no default image endpoint). `PO_API_TIMEOUT` governs provider HTTP timeouts. Worker Control exports endpoint env names when launching the bundled worker.
- FACT: Default runtime paths stay under `~/Downloads/PromptOrchestrator` (output/logs/samples/data); `scripts/clean_samples.sh` now wipes the Downloads output/logs alongside legacy `samples/` paths so resets align with the packaged app defaults.

## 2025-12-17 Desktop Coordinator
- FACT: Canonical runtime app is `/Applications/PromptOrchestrator.app`; all other app copies are archived under `~/PromptOrchestrator_archive/legacy_dist` or `~/PromptOrchestrator_archive/builds`.
- FACT: Runtime output root is normalized to `~/Downloads/PromptOrchestrator` with `output/`, `logs/`, `presets/`, `samples/`; extra runtime state is archived under `~/PromptOrchestrator_archive/backups` for clean first-run behavior.
- FACT: Workspace archive root is `~/PromptOrchestrator_archive` with `builds/`, `backups/`, `experiments/`, and `legacy_dist/` subfolders for historical artifacts.

## 2025-12-19T13:45Z Desktop Coordinator
- FACT: App Store Connect approved macOS App Version 0.0.9 (CFBundleVersion 0.0.10) for Prompt Orchestrator; status is Pending Developer Release and ready to ship. Submission ID 6e427551-912f-47db-b8d9-42706771d3d3; store record https://apps.apple.com/app/prompt-orchestrator/id6755568573. Team appreciation broadcast logged in coordination/group_chat.md.

## 2025-12-19T13:58Z Desktop Coordinator
- FACT: Kiosk UI prepped for next build: dismissable Quickstart tile, diagnostics toggle (posts to `/telemetry` when enabled), job stats counters, and a local “Recent & Presets” list.
- FACT: Backend exposes `/telemetry` logging to `~/Downloads/PromptOrchestrator/telemetry.log` when `PO_TELEMETRY_ENABLED=1` (override path via `PO_TELEMETRY_LOG`). Disabled by default; endpoint returns `{"status": "disabled"}` when off.

## 2025-12-22T06:20Z Desktop Coordinator
- FACT: macOS bundle version is now 0.1.0 (build 0.1.0) via `PromptOrchestrator.spec`; packaging uses the same version for MAS builds.
- FACT: `build_app.sh` compiles `desktop/storekit_entitlements.swift` into `desktop/storekit_entitlements` and the helper is bundled into the app for StoreKit 2 entitlement refresh.
- DECISION: Studio subscription entitlements are sourced from the StoreKit helper binary; failures/defaults remain CORE to preserve v1 behavior.

## 2025-12-22T06:35Z Desktop Coordinator
- FACT: `desktop/build_mas_pkg.sh` now signs the StoreKit helper with sandbox entitlements to satisfy Transporter validation for embedded executables.
- FACT: macOS MAS package rebuilt for 0.1.0 with updated signing (StoreKit helper sandboxed).

## 2025-12-22T07:30Z Desktop Coordinator
- FACT: macOS build number bumped to 0.1.1 (CFBundleVersion) to satisfy Transporter validation; marketing version remains 0.1.0.
- FACT: MAS package rebuilt for 0.1.1 build with updated hash/size in release_manifest.json.

## 2025-12-22T07:45Z Desktop Coordinator
- FACT: StoreKit helper now uses a dedicated sandbox entitlements file (`desktop/entitlements_helper.plist`) that omits application identifiers so nested executables pass TestFlight validation.
- FACT: MAS package rebuilt again for build 0.1.1 after helper entitlements update (hash/size updated in release_manifest.json).

## 2025-12-22T07:55Z Desktop Coordinator
- FACT: MAS package rebuilt after helper entitlements fix; release_manifest.json updated with latest size/hash for build 0.1.1.

## 2025-12-22T08:00Z Desktop Coordinator
- FACT: macOS build number bumped to 0.1.2 after Transporter rejection for build 0.1.1; MAS package rebuilt and release_manifest.json updated.
