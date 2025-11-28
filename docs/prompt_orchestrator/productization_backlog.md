# Prompt Orchestrator Productization Backlog

_Date: 2025-11-02_

## Feature polish & UX
- [x] Demo-mode toggle with bundled queue/status/jobs JSON for offline demos.
- [x] Inline error states and loading indicators on Dashboard + Jobs views.
- [x] Manual retry/claim job actions with status badges and refreshed metrics.
- [x] Settings "Test Connection" workflow with success/failure feedback.
- [x] Job detail drawer (render full prompt with metadata and inline actions).
- [x] Job history timeline with API-backed detail sheet.
- [x] Pagination controls for large job sets (page size + navigation).
- [x] Search field for IDs/prompts (instant filter w/ demo data).
- [ ] User notifications (local + push) when high-priority jobs complete.
- [x] Creator Kit importer pipeline (`scripts/import_creator_scene.py` + `mcx_ops.py orchestrator import-scene`).

## macOS release readiness
- [x] build_dmg.sh codifies codesign/notarize flow with env-driven settings.
- [x] Produce placeholder icon set (AppIcon.appiconset with 1024px base) — replace with final branding before submission.
- [x] Decide on auto-update channel (Sparkle, App Store only, etc.).
- [x] Decide on update channel (App Store primary, Sparkle deferred).
- [x] Integrate crash/error telemetry (Sentry SDK wired with env-driven opt-in).

## App Store Connect
- [x] App Store submission checklist drafted (docs/prompt_orchestrator/app_store_checklist.md).
- [ ] Register bundle ids (`dev.metacortex.promptorchestrator` for macOS/iOS).
- [ ] Create App Store Connect records and upload notarized build for TestFlight.
- [ ] Capture screenshot set (Dashboard, Jobs, Submit, Settings w/ demo data) via `npm run screenshot`.
- [ ] Finalize privacy policy & support URL hosting (e.g., https://metacortex.dev/support).

## Web distribution & licensing
- [x] Document Gumroad/Stripe fulfillment concept with license key roadmap.
- [x] Implement stubbed license check in app (feature-flagged UI, local validation).
- [x] Replace stub verification with real HTTPS backend (Next.js route now uses Supabase `licenses` + `license_activations`; receipt validation hook TBD).
- [x] Add license activation view (hidden behind feature flag) and connect to future verification endpoint.
- [x] Automate DMG upload to Gumroad after notarization (`scripts/publish_prompt_orchestrator_release.py`, `./scripts/mcx_ops.py orchestrator release`).
- [x] Publish "Farm Exteriors" Gumroad paketi (https://metacortexlab.gumroad.com/l/farm-exteriors, PWYW $9 min).
- [x] Ko-fi membership tier'larını aç (Supporter $5 / Early Access $12, https://ko-fi.com/metacortexstudio mağaza linki).
- [x] Route-aware queue + worker: `/jobs` çoklu prompt desteği, heuristik modality/route sınıflaması, claim için route filtresi, macOS/Linux `jobs_worker.py` dış servis köprüsü, `scripts/test_worker.py` dry-run.
- [ ] Supporter & Gumroad cross-promo otomasyonu (Zapier/Webhook + e-posta şablonları).
- [ ] Sync Prompt QA Analyzer CLI schema/report çıktıları ile antipaternleri paylaş (docs/status_report.md, docs/progress_log.md referans alınacak).

## Marketing & support
- [ ] Landing page refresh (hero, feature grid, pricing tiers, demo video).
- [x] Support playbook (SLA, channel, templates).
- [x] Privacy policy draft prepared (needs legal review).
- [x] FAQ/Troubleshooting guide (docs/support/faq.md).
- [x] Landing page outline drafted (docs/marketing/landing_page_outline.md).
- [x] Release notes template ready (docs/marketing/release_notes_template.md).
- [x] Getting Started + Troubleshooting docs in docs/ or web support.
- [x] Farm Creator Kit v1 paketlendi (`tools/farm_studio/dist/creator_kit/`, `dist/farm_creator_kit_v1.zip`) ve importer komutu/Quickstart dokümantasyonu güncellendi; Gumroad/Ko-fi listing’lerinde kullanılacak changelog hazır.
- [ ] Define response SLA + workflow for help@metacortex.dev inbox.

> Legend: checked = addressed in this iteration, unchecked = queued for next pass.

_Not_: Bu oturum Prompt Orchestrator kodunda değişiklik yapmadı; mevcut durum yukarıdaki maddeler ve `docs/status_report.md` ile senkron.

## 2025-11-02T18:55Z Master Snapshot

### Overall Focus
- Build the MetaCortex "AI empire" holding: short-term cashflow feeds long-term products.
- Revenue rule: keep **11%** personal buffer, reinvest **89%** each month to accelerate growth.
- Quick cash streams already live: Ko-fi supporter tier, Farm Exteriors prompt pack, Status Concierge service, paid Office Hours. Presales + beta bundles launch next.

### Product Tracks & Status
1. **Prompt Orchestrator App**
   - ✅ PyWebView desktop kiosk, DMG packaging, Windows/Linux scripts, licensing UI stub, icon pipeline docs.
   - ✅ Next.js kiosk web app lives in `Projects/prompt-orchestrator-kiosk-web`; build succeeds with new `app/globals.css`. Licensing backend + Supabase keys still TODO; placeholder icon set must be replaced.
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
6. **Render Moodboard Builder** – Sharing/export toasts, storage demo complete; hash’li paylaşım doğrulaması ve Playwright tabanlı PDF export pipeline devrede.
7. **Animatrix Studio** – Planned; GPU budget reserved after other launches.

### Financial / Ops
- 1,111 € launch budget prepped; 4,000 € month-1 revenue target with 89% reinvest plan. 3/6/12/24‑month projections documented.
- Offshore Plan C (Belize IBC + Caye International Bank) drafted; waiting for revenue spike to trigger KYC, bank reference, business plan email.

### Immediate Next Actions
1. Retake kiosk screenshot set via `cd Projects/prompt-orchestrator-kiosk-web && npm run screenshot`.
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
