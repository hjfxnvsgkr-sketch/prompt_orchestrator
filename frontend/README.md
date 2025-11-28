# Render Farm Command Center UI

Next.js (App Router) dashboard covering operations, finance, and client experiences.

## Available Routes
- `/` – Landing hub
- `/ops` – Operations command center (fleet overview, queue health, workflow builder)
- `/finance` – Finance analytics summary
- `/client` – Concierge client portal overview

## Development
```bash
cd frontend
npm install
npm run dev
```

Copy `.env.example` to `.env.local` and fill:

- `NEXT_PUBLIC_CORE_API` → backend serving `/stripe/checkout-session`, `/portal/dashboard`, `/fleet/providers`, `/scheduler/jobs/schedule`
- `NEXT_PUBLIC_SITE_URL` → public site base (used for checkout redirects)
- Optional overrides: `NEXT_PUBLIC_CHECKOUT_SUCCESS_URL`, `NEXT_PUBLIC_CHECKOUT_CANCEL_URL`

### PWA & Native Paketleme
- PWA manifesti `src/app/manifest.ts` ile tanımlı, ikonlar `public/icons` altına yerleştirilir.
- Capacitor ile native paketleme için:
  ```bash
  npx @capacitor/cli init render-farm-command-center
  npx cap add ios
  npx cap add android
  ```
  Ardından `npx cap sync` komutu ile güncel web build’i native projelere aktar.
- Placeholder ikon seti tasarım ekibi tarafından güncellenecek; asset prompt brief `coordination/group_chat.md` ve `docs/status_report.md` kayıtlarında bulunuyor.

## Design System
- Tailwind CSS + shadcn-inspired components (to be expanded)
- React Flow for automation workflow builder (currently mocked)

API integration stubs live in `src/lib` (to be created) and will be wired to the backend gateway.

> Not: Render Moodboard Builder web uygulaması aynı monorepo içinde ilerliyor; güncel durum için `docs/status_report.md` dosyasına bakabilirsiniz.

### Creator Kit sahnelerini import etme
- Farm Studio exporter → JSON üretmek için `tools/farm_studio/README.md` içindeki **Ctrl+S** akışını kullanın.
- `tools/farm_studio/scripts/package_creator_kit.sh v1` komutu örnek sahneleri ve Quickstart’ı `tools/farm_studio/dist/creator_kit/` altında toparlayıp `dist/farm_creator_kit_v1.zip` paketini üretir.
- Prompt Orchestrator workspace’ine sahne aktarmak için repo kökünden `./scripts/mcx_ops.py orchestrator import-scene tools/farm_studio/dist/creator_kit/scenes/farm_square.json --workspace records/orchestrator_beta/<tarih>_<slug>` komutunu çalıştırın; loglar `notes/scene_import_log.md` dosyasına eklenir.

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
