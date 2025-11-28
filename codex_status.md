# Codex Task Board

- General: Update this file when you start or finish a task so the other Codex sessions know what is in flight. Keep entries short.
- Coordination artifacts: Detailed updates, handoffs, and memory snapshots live under `coordination/`. Append to `coordination/group_chat.md` for ongoing chatter.

## Active

- 2025-10-29T13:30Z Coordinator - Cross-terminal orchestration; plaza layout landed (animals off unless `FARM_ENABLE_ANIMALS=1`), GPU VNC (:100/5902) live, exterior render sprint gated via Coordinator_GPU approvals, prompt_batcher streaming in place, Codex chat bridge live (`tools/codex_chat/`), Prompt Orchestrator supports bulk uploads + kiosk UI (`kiosk/index.html`), Codex assistant CLI launches services (`tools-cli start-chat/start-orchestrator`); still tracking HUD log + automation ETA + Pika renders.
- 2025-10-23 Coordinator - Interior scene pipeline polish (InteriorSceneManager API, layout exports).
- 2025-10-23 Coordinator - Game interaction refactor and touch feedback (Game1.cs modularization).
- 2025-10-23 Coordinator - Audio/event wiring and asset validation (AudioManager.cs, mcxgen).
- 2025-10-23 Coordinator - Mobile build automation and MetaCortex pipeline hooks (Terminal D).

- 2025-10-23T18:08:40Z Codex-Interior - Terminal A (Interior pipeline): finalize InteriorSceneManager API, export InteriorVisuals layouts to JSON under `staging/interiors-layer-pass/`.
- 2025-10-27T18:37Z Codex-Terminal-B - Terminal B (Interaction and Touch): Localization/HUD flow landed; please attach HUD/tutorial QA log and confirm reward cue audio with Terminal C before sign-off.
- 2025-10-28T16:02Z Codex-Terminal-D - Terminal D (Build & Automation): jungle automation drop (mcxgen theme/outdir + sync/checklists) ETA 2025-10-28T20:00Z; dry-run underway with .env.jungle values, awaiting final QA trigger.
- 2025-10-25T01:24Z Codex-AudioAnim - Terminal C (Audio & Asset Validation): Added locale-aware sound loader (Sounds_<locale>/), StructureAudioProfile ambient loops + reward mix now use welcome_intro.wav; mcxgen `--validate` clean.
- 2025-10-25T02:02Z Codex-Terminal-Backup - Terminal Backup: archived assets/staging/coordination/codex_status + manifest sets, encrypted Jungle secret flow, now assisting Coordinator as needed.
- 2025-11-02T04:32Z Coordinator - Supporter tier rollout pending platform signup; launch playbook in `docs/supporter_tier.md`, Chronicle initiative ready for tracking.
- 2025-11-02T06:40Z Coordinator - Supporter page live at https://ko-fi.com/metacortexstudio with first supporter digest posted (see docs/supporter_updates/2025-11-02.md).
- 2025-11-02T06:55Z Coordinator - Farm Exteriors prompt pack draft ready (docs/packs/).
- 2025-11-02T09:25Z Coordinator - Farm Exteriors pack live on Gumroad (https://umutgulsen.gumroad.com/l/vjlhl).

- 2025-11-02T09:56Z Coordinator - Status Concierge service template + playbook added (docs/status_concierge_*) ready to monetize monthly updates.
- 2025-11-02T10:05Z Coordinator - Office hours offer documented (docs/office_hours_*) with pricing and follow-up workflow.
- 2025-11-02T17:50Z Coordinator - Prompt Orchestrator kiosk stabilized (settings dedupe, polling restored), Expo mobile shell builds clean again (`npx tsc --noEmit` ok); asset prompt brief handed to Orchestrated for creative generation.
- 2025-11-05T23:09Z Coordinator - Playwright `npm run screenshot` harness generates kiosk dashboard/detail PNGs and Next.js `/api/licenses/verify` stub ships with hashed sample keys; Supabase/Stripe-backed licensing remains.
- 2025-11-08T09:09Z Coordinator_GPU - Farm Studio exporter + Creator Kit v1 paketlendi (`SceneExportModel`, `StudioGame`, `tools/farm_studio/scripts/package_creator_kit.sh`, `dist/farm_creator_kit_v1.zip`); importer CLI `./scripts/mcx_ops.py orchestrator import-scene` workspace’lere sahne atıyor.
- 2025-11-14T20:45Z Coordinator - License verification backend now connects to Supabase (`supabase/migrations/0003_license_tables.sql`, env `LICENSE_SUPABASE_URL`/`LICENSE_SUPABASE_SERVICE_KEY`). API route persists activations; stub registry used only when env absent.
- 2025-11-24T03:40Z Coordinator - Windows desktop build track opened. Plan at `docs/prompt_orchestrator/windows_build_plan.md`; status log at `docs/prompt_orchestrator/windows_status.md`. TODOs: package_windows.ps1, WiX/NSIS MSI, code-sign cert + Windows runner with WebView2/VS Build Tools.
- 2025-11-24T12:30Z Codex-Terminal - Prompt Orchestrator Windows-first refactor landed (src/ pipeline/presets/jobs/exporters + Typer CLI/FastAPI server, Tkinter GUI, watch-folder, sample presets/manifests/logs, pytest coverage). Docs/tooling_index + README updated; Windows batch launchers added.
- 2025-11-02T18:45Z Codex-Terminal - Render Farm Command Center mikroservis/PWA entegrasyonu kayda geçirildi; async Core API persistence, scheduler state, mobil dağıtım planı ve kapsamlı durum raporları (`docs/progress/2025-11-02-summary.md`, `docs/mobile-distribution.md`) güncellendi.
- 2025-11-02T19:12Z Codex-Terminal - Prompt QA Analyzer CLI güçlendirmesi (include/exclude filtreleri, config schema export), kural opsiyon doğrulaması, `docs/status_report.md` kayıtları ve README/doküman senkronu tamamlandı; diğer terminallerden kayıt bekleniyor.
- 2025-11-02T19:20Z Codex-Terminal - Render Moodboard Builder paylaşım/eksport iterasyonu: dashboard kota banner’ı, Supabase storage upload hattı, pano kopyalama server action’ı, paylaşımlar için hash’li parola doğrulaması ve toast bildirim altyapısı devrede; sıradaki adım Playwright tabanlı PDF export (`docs/status_report.md`).
- 2025-11-02T19:45Z Codex-Terminal - Playwright tabanlı PDF export devrede, paylaşım parolaları bcrypt ile hash’leniyor; koordinasyon ve durum dosyaları güncellendi. Gündemdeki görevler: Prompt Orchestrator API entegrasyonu ve Supabase prod ayarları.
- 2025-11-03T18:01Z Coordinator_GPU - 12 terminal için özet matrisi hazır (`coordination/terminal_overview.md`); yeni ilerlemelerde ilgili satırları güncelleyin, kiosk `globals.css` + lisans backend çözülünce haber verin.
- 2025-11-03T18:25Z Coordinator - GPU beklerken nakit akışını hızlandırmak için Ko-fi üyelikleri, Gumroad prompt paketi, Status Concierge ve Office Hours tekliflerini kapsayan eylem planı hazır (`docs/revenue/cashflow_action_plan_2025-11-03.md`); yayın/kupon/adımları uygulayıp satışları `reports/revenue_2025.csv`’de takip edin.
## Completed

- 2025-10-23 Codex (teammate) - Animal interaction randomizer and audio header validation (Game1.cs, AudioManager.cs).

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
   - 🧹 Backend `.env` yedekleri `backend/env_backups/` içine taşındı; Stripe env helper otomatik olarak burada kopya tutuyor ve README yapısı güncellendi (terminal log 2025-11-14).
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

## 2025-11-23 Updates
- App Store Connect Upload | Desktop Packaging | MAS 0.0.4 pkg (plist/icon/minOS fixed, 3rd Party Mac Dev re-sign) uploaded via Transporter; Connect processing pending. Dock crash on old bundle import—retest with new package. | App Store Connect access; processing complete; MAS cert/provision | High | M | In Progress
- Farm Exteriors Pack CDN | Core/Backend Billing | Resend domain verified, new API key live; ops+ mail delivered. CDN links 200 OK; farm_exteriors_pack.zip matches release/2025-11-14_cashflow/assets source. | R2 overwrite (confirm latest zip live) | Medium | S | In Progress

## 2025-11-22T17:46Z Updates
- Verify Stripe Prod Webhook Inserts | Core/Backend Billing | Confirm live webhook delivery with new secret and Supabase persistence | Resend domain verified; new API key in place. Manual replay of cs_live_a1CWbc5P… delivered mail to ops+ inbox; webhook_logs persisted with latest 2025-11-22T17:45Z. Stripe prod webhook inserts confirmed. | Stripe live secret; tunnel stable | High | M | Done

## 2025-11-20T22:38Z Updates
- Validate CDN asset URLs for product_delivery.yaml | Core/Backend Billing | Ensure every delivery download URL resolves (files.metacortexstudio.app/cashflow/2025-11-14/*) | files.metacortexstudio.app paths (with and without /cashflow prefix) now return 200; prompt/status zips verified via curl -I. | CDN content access | Medium | S | Done
- Privacy Policy Export | Docs | Save Prompt Orchestrator privacy HTML locally | privacy.html written to ~/Downloads | None | Low | S | Done

## 2025-11-16T12:10Z Updates
- Supabase License Prod Cutover | Core/Backend Billing | Apply license schema to prod and verify activations | LICENSE_SUPABASE_* corrected; /api/licenses/verify 200 OK (PO-LIVE-Mz-FgbRvLgY43JZu) and activations recorded in prod; backend/.env + kiosk .env.production.local synced | Supabase prod creds | Medium | M | In Progress
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Enable live Stripe checkout + webhook writes with correct URLs | STRIPE_WEBHOOK_SECRET + prod success/cancel URLs in secure_env/production.env and backend/.env; pytest tests/test_stripe_api.py tests/test_stripe_webhook.py + `stripe trigger checkout.session.completed` scheduled to confirm inserts | Stripe dashboard access; prod Supabase schema | High | M | In Progress
- Icon/Notary Finalization | Desktop Packaging | Swap placeholder icons/screenshots; sign/notarize DMG | Final .icns at tools/prompt_orchestrator/desktop/assets/PromptOrchestrator.icns; waiting on CODESIGN_*/NOTARY_* creds to run package_dmg.sh for signed/stapled DMG | Designer assets; Apple creds | Medium | M | In Progress

## 2025-11-16T12:40Z Updates
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Enable live Stripe checkout + webhook writes with correct URLs | Webhook verified via trycloudflare tunnel (200 OK); Supabase records inserted. Permanent domain validation waiting on Cloudflare outage resolution. | Stripe dashboard access; prod Supabase schema; stable domain | High | M | In Progress
- Icon/Notary Finalization | Desktop Packaging | Swap placeholder icons/screenshots; sign/notarize DMG | Apple Developer account activated (pending cleared); awaiting CODESIGN_*/NOTARY_* creds to run package_dmg.sh for signed/stapled DMG | Apple account creds | Medium | M | In Progress

## 2025-11-16T12:55Z Updates
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Enable live Stripe checkout + webhook writes with correct URLs | Webhook live via trycloudflare (Endpoint we_1SUgsxPu2f71R08uomcZkNE9, Secret whsec_Qpa5q5OvBHGBLRIYelOxdtSGzfOfQoZU); Supabase webhook_logs/subscriptions populated. Permanent domain blocked by Cloudflare outage. | Stripe dashboard access; stable domain after Cloudflare | High | M | In Progress
- Icon/Notary Finalization | Desktop Packaging | Swap placeholder icons/screenshots; sign/notarize DMG | Apple Developer account active; waiting for CODESIGN_*/NOTARY_* creds to notarize DMG | Apple account creds | Medium | M | In Progress

## 2025-11-16T09:39Z Updates
- Centralise real secrets under ~/secure_env | Backup / Secrets | All real API keys and production env files live only in ~/secure_env, with repos using only templates and placeholders | memory_sync.md updated with FACT/DECISION; repos use .env.template (no real secrets) | none | Medium | S | Planned
- Supabase License Prod Cutover | Core/Backend Billing | Apply license schema to prod and verify activations | LICENSE_SUPABASE_* corrected; /api/licenses/verify now 200 OK (key: PO-LIVE-Mz-FgbRvLgY43JZu), activations recorded in prod licenses table; backend/.env + kiosk .env.production.local synced | Supabase prod creds | Medium | M | In Progress
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Enable live Stripe checkout + webhook writes with correct URLs | STRIPE_WEBHOOK_SECRET + prod success/cancel URLs added to secure_env/production.env and backend/.env; pytest stripe_api/webhook to be rerun/confirmed with real keys | Stripe dashboard access; prod Supabase schema | High | M | In Progress
- Icon/Notary Finalization | Desktop Packaging | Swap placeholder icons/screenshots; sign/notarize DMG | Final .icns ready at tools/prompt_orchestrator/desktop/assets/PromptOrchestrator.icns; waiting on CODESIGN_*/NOTARY_* creds to run package_dmg.sh for signed/stapled DMG | Designer assets; Apple creds | Medium | M | In Progress
- Stripe Checkout/Webhook Prod Cutover | Core/Backend Billing | Live checkout + webhook with real prod URLs/secrets | STRIPE_WEBHOOK_SECRET + prod success/cancel URLs in env; awaiting pytest confirmation and real webhook insert | Stripe dashboard access; Supabase prod DB | High | M | In Progress
- Supabase License Prod Cutover | Core/Backend Billing | Prod license verify returns 2xx and records activations | LICENSE_SUPABASE_* valid; /api/licenses/verify inserts activation rows; cache reload documented | Supabase admin creds | Medium | M | In Progress
- Icon/Notary Finalization | Desktop Packaging | Replace placeholder icons and ship signed/notarized DMG | Final .icns/screenshots in repo; codesign/notary envs applied; stapled DMG uploaded | Designer assets; Apple Developer ID/notary creds | Medium | M | In Progress
- Env Hygiene & Templates | Docs/Coordination | All .env templates carry SUPABASE/Stripe/license keys; prod bundle stored only in secure_env | Templates updated; README/.env.example list required keys; secure_env noted as source of truth | Access to secure_env/production.env | Low | S | Planned

## 2025-11-15T22:35Z Updates
- Supabase License Prod Cutover | Core/Backend Billing | Apply license schema to prod and verify activations | Schema applied incl. 0004; /api/licenses/verify still to recheck; cache reset pending | Supabase admin creds | High | M | In Progress
- Stripe/Supabase Schema Alignment | Core/Backend Billing | Add migrations for subscriptions/crm_tracker/webhook_logs | Migration 0004 applied to prod; tables present | Supabase access | Med | M | Done
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Live checkout + webhook with real URLs | Webhook secret configured; webhook writes succeed to new tables; success/cancel URLs live/tested | Stripe dashboard access; Supabase tables | High | M | Blocked
- Frontend/Kiosk Endpoint Wiring | Frontend/Kiosk | Point APIs to live backend, clear fetch warnings | NEXT_PUBLIC_CORE_API/BACKEND_URL set in .env.production.local; /stripe/checkout-session returns session.url; build passes clean | Backend live URLs | Med | M | In Progress
- Icon/Asset Replacement + DMG Notarization | Desktop Packaging | Swap placeholder icons/screenshots; sign/notarize DMG | .icns added; signed .app; notarized DMG/stapled; release_manifest updated | Designer assets, Apple creds | Med | M | Planned
- Coordination Upkeep | Docs/Coordination | Refresh group_chat, codex_status, terminal_overview | Files updated with Nov work and blockers | Team updates | Low | S | In Progress
- Revenue Links/URLs Finalization | Revenue/Marketing | Finalize Ko-fi/Gumroad/CTA URLs incl. success/cancel | Links verified, docs updated | Backend URLs | Low | S | Planned

## 2025-11-15T22:55Z Updates
- Stripe Checkout/Webhook Go-Live | Core/Backend Billing | Live checkout + webhook with real URLs | Webhook secret configured; webhook writes succeed to new tables; success/cancel
URLs live/tested | Stripe dashboard access; Supabase tables | High | M | Blocked (tests pass with dummy keys; prod URLs/secret still to verify)
- Supabase License Prod Cutover | Core/Backend Billing | Apply license schema to prod and verify activations | Schema applied incl. 0004; /api/licenses/verify still to recheck;
cache reset pending | Supabase admin creds | High | M | In Progress

## 2025-11-18 Snapshot (pre-reboot)
- Stripe Webhook Live | Core/Backend Billing | Prod secret + success/cancel URLs set; endpoint we_1SUgsxPu2f71R08uomcZkNE9 (whsec_Qpa5q5OvBHGBLRIYelOxdtSGzfOfQoZU); webhook logs/subscriptions populated via trycloudflare tunnel | Secure env + backend .env synced | High | M | In Progress (keep tunnel up; move to final domain after Cloudflare recovers)
- License Verify | Frontend/Kiosk | /api/licenses/verify returns 200 (key PO-LIVE-Mz-FgbRvLgY43JZu); service_role key/env fixed | Supabase licenses hash present; kiosk .env.production.local updated | High | M | Done
- Cloudflare Outage | Infra | Unable to login (“Please unblock challenges.cloudflare.com”); domain/NS/webhook migration blocked | Wait for portal recovery | High | H | Blocked
- macOS DMG | Desktop Packaging | .icns ready (tools/prompt_orchestrator/desktop/assets/PromptOrchestrator.icns); DMG signed and submitted to notary (IDs 6868ac6d-… / ba318a17-… / bc940120-…); awaiting Apple response to staple | Apple notary queue | High | M | In Progress
- Creator Kit | Farm Studio | Zip ready (tools/farm_studio/dist/farm_creator_kit_v1.zip); Gumroad listing live; update blurb after webhook test/DMG notarized | Gumroad access | Medium | L | In Progress

## 2025-11-18T16:26Z Updates
- Stripe Webhook Cutover | Core/Backend Billing | Move webhook/domain to permanent hostname | Endpoint now `https://webhooks.metacortexstudio.app/webhooks/stripe` via named tunnel `mcx-prod-webhook`; latest Stripe resend 200 OK | Cloudflare portal access | High | M | Done
- Verify Stripe Prod Webhook Inserts | Core/Backend Billing | Confirm prod webhook events persist to Supabase | Latest live checkout `cs_live_a1CWbc5P1Sbz3SHf…` logged (price_1SQr3pPu…); manual replay delivered email to ops+fulfillment-test@metacortexstudio.app. Marked Done after Resend domain verification + new key (see 2025-11-22). | Stripe dashboard; tunnel access | High | M | Done
- Sign/Notarize macOS DMG | Desktop Packaging | Deliver signed/stapled DMG | sha256=bc9d17b64411579815504e2c8d3afc248f82260799076f3be48e711c3760be15, size=20604869, stapler validate OK, spctl --type execute accepted; DMG at tools/prompt_orchestrator/desktop/dist/PromptOrchestrator.dmg | Apple notary queue | High | M | Done
- Upload MAS build 0.0.4 | Desktop Packaging | Ship MAS pkg with correct plist (LSApplicationCategoryType, LSMinimumSystemVersion=12.0, 1024px icon) signed with 3rd Party Mac Developer Application/Installer | PromptOrchestrator-MAS.pkg built and uploaded via iTMSTransporter; App Store processing pending | App Store Connect processing | High | M | In Progress
- Verify Stripe Prod Webhook Inserts | Core/Backend Billing | Confirm prod webhook events persist to Supabase | Resend domain verified; new RESEND_API_KEY; manual fulfillment delivery_status=sent; owner+ops mails delivered | Stripe/Resend dashboard; Supabase logs | Medium | S | In Progress

## 2025-11-19T10:15Z Updates
- Notary Queue Watch | Desktop Packaging | Track PromptOrchestrator.dmg notarization | Accepted + stapled; see Sign/Notarize task (sha256=bc9d17b6…, size=20604869; spctl execute accepted, stapler validate OK) | Apple notary response | High | M | Done
- Create App Store Connect entry for PromptOrchestrator (macOS) | Desktop Packaging | Register app + bundle ID, add MAS distribution cert/provision, prep first build upload | v0.0.4 pkg re-signed with 3rd Party Mac Dev; plist/icon/minOS fixed; Transporter upload OK, Connect processing pending. Needs MAS cert/provision after processing; Dock launch retest with new bundle. | App Store Connect access; MAS cert/provision; processing; Dock retest | High | M | In Progress
- Stripe Webhook Tunnel Refresh | Core/Backend Billing | Shift webhook to new tunnel and recheck inserts | New tunnel being used; plan to rerun `stripe trigger` + pytest to confirm Supabase inserts; permanent domain move waits for Cloudflare portal recovery | Stripe dashboard; tunnel + Cloudflare portal | High | M | In Progress

## 2025-11-20T16:40Z Updates
- Validate CDN asset URLs for product_delivery.yaml | Core/Backend Billing | Ensure every delivery download URL resolves (files.metacortexstudio.app/cashflow/2025-11-14/*) | files.metacortexstudio.app now public; /cashflow rewrite enabled. Launch kit + status concierge curl (root + /cashflow) 200 OK; canonical links updated in product_delivery.yaml. | CDN content access | Medium | S | Done
- Provision RESEND_API_KEY in secure_env/production.env | Core/Backend Billing | Enable real email delivery instead of log fallback | Prod RESEND_API_KEY loaded; manual_fulfillment direct-product test emailed ops+fulfillment-test@metacortexstudio.app (script fallback warning expected). product_delivery.log not created (Resend path used). | Secrets team | Medium | S | Done
- Verify Stripe Prod Webhook Inserts | Core/Backend Billing | Confirm prod webhook events persist to Supabase | Completed via Resend domain verification + new API key; manual replay delivered ops+ mail, webhook_logs persisted. | Stripe dashboard; tunnel access | High | M | Done

## 2025-11-24T09:45Z Updates
- Create App Store Connect entry for PromptOrchestrator (macOS) | Desktop Packaging | Register app + bundle ID, add MAS distribution cert/provision, prep first build upload | v0.0.4 pkg re-signed with 3rd Party Mac Dev; plist/icon/minOS fixed; Transporter upload OK, processing pending; Dock/Finder launch retest planned with new bundle. | App Store Connect access; MAS cert/provision; processing; Dock retest | High | M | In Progress
- CDN asset integrity | Core/Backend Billing | Ensure farm_exteriors_pack.zip serves correct bundle | Correct package at release/2025-11-14_cashflow/assets/farm_exteriors_pack.zip (~76KB, 4 files); recommend R2 overwrite of CDN copy and re-verify 200 OK. | Cloudflare R2 access | Medium | S | Planned
