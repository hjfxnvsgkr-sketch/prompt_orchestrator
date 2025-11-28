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
- FACT: Documented support placeholders and “no in-app purchase; web-only payments” in `docs/app_store_support.md`.
- FACT: Clarified macOS dev backend command (`python3 server.py` on 8060) in `desktop/README_desktop.md`; Windows-first 8070 command is optional via PYTHONPATH note.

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
