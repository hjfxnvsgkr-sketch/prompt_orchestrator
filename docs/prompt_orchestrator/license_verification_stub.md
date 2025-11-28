# License Verification Stub – Prompt Orchestrator

_Last updated: 2025-11-15_

## Overview
- License activation UI is hidden behind `PROMPT_LICENSE_ACTIVATION=1`.
- `LicenseVerifier` actor calls `POST https://license.metacortex.dev/api/verify` (Next.js route in `Projects/prompt-orchestrator-kiosk-web`) and can be overridden via `PROMPT_LICENSE_ENDPOINT` (useful for local stubs). Set `PROMPT_LICENSE_ALLOW_STUB=0` when you want network failures to surface instead of falling back to demo prefixes.
- If env vars `LICENSE_SUPABASE_URL` + `LICENSE_SUPABASE_SERVICE_KEY` are provided, the route reads/writes Supabase tables (`licenses`, `license_activations`).
- When env vars are missing, it falls back to the in-memory registry defined in `src/lib/licenseData.ts` (sample prefixes `PO-DEMO-`, `PO-STD-`, `PO-PRO-`).
- Device fingerprints are generated client-side by hashing the hardware UUID + bundle identifier (stored once in `UserDefaults`), so Supabase only receives anonymized device IDs.
- `.env.example` inside the kiosk project documents the variables needed for dev/prod builds.
- `supabase/README.md` + `scripts/license_backend/bootstrap_supabase.sh` describe how to link and push migrations to the production Supabase project.

## Storage
- Client side: `LicenseStatusStore` persists activation data in `UserDefaults` (key: `PromptOrchestrator.LicenseStatus`).
- Server side: Supabase tables created via `supabase/migrations/0003_license_tables.sql`.
  - `licenses`: `license_key_hash`, `plan`, `status`, `seat_limit`, `expires_at`, `note`, `metadata`.
  - `license_activations`: `license_id`, `device_id`, `product`, `version`, `metadata`, `activated_at`.
- Service-role key required for the API route (set `LICENSE_SUPABASE_SERVICE_KEY`).

### Supabase License Admin CLI
- `Projects/prompt-orchestrator-kiosk-web/scripts/license-admin.mjs` provides a tiny helper to issue/revoke/show licenses directly in Supabase.
- Usage:
  - `npm run license:cli -- issue --plan lifetime --seat-limit 3 --metadata '{"source":"gumroad"}'`
  - `npm run license:cli -- revoke --key PO-STD-1234-5678 --note "Chargeback refund"`
  - `npm run license:cli -- show --key PO-STD-1234-5678 --with-activations`
- CLI expects `LICENSE_SUPABASE_URL` + `LICENSE_SUPABASE_SERVICE_KEY` env vars. Keys are always normalized to uppercase and hashed before insert.

## Future TODOs
1. Wire Gumroad/Ko-fi webhooks to upsert rows into `licenses` (currently manual).
2. ✅ Include device fingerprint in payload (hashed hardware UUID + bundle id) – shipped in macOS LicenseVerifier (stored once + hashed before send).
3. Add Supabase admin endpoint (revoke, reset seats) + UI.
4. Surface network errors distinctly (retry messaging, offline grace period).
5. Sync license state to orchestrator for server-side enforcement (optional).
6. Refer to `docs/status_report.md` & `docs/progress_log.md` for cross-team notlar (Prompt QA Analyzer ile lisans akışı eşgüdümü).

## QA Notes
- In demo mode (`Use Demo Queue Data`), activation still succeeds; status persists between launches.
- To reset activation, call `LicenseStatusStore.save(nil)` or delete app defaults.
- Keep proof-of-purchase instructions in FAQ until backend enforcement is live.

_Not_: Bu terminal Render Moodboard Builder geliştirmelerine odaklandı; lisans stub’ında değişiklik yok.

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
6. **Render Moodboard Builder** – Sharing/export toasts, storage demo complete; hash’li paylaşım doğrulaması tamam, Playwright tabanlı PDF export pipeline gündemde.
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
