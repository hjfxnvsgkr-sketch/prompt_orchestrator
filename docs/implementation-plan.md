# Implementation Plan

## Sprint 0 (Week 1) – **Tamamlandı**
- [x] Architecture decisions (Celery + ClickHouse plan) ve taslak şemalar.
- [x] Lokal dev stack (docker-compose) + temel Vault/Doppler planı.
- [x] CI pipeline (GitHub Actions), container Dockerfile’ları, progress logging.
- [x] Wireframe & API contract review.

## Sprint 1 (Weeks 2-3) – **Devam Ediyor**
- [x] Fleet onboarding persistence + heartbeat ingestion (Core API + agent stub).
- [±] Scheduler-service ↔ Orchestrator entegrasyonu: iç scheduler/persistence tamam, gerçek orchestrator API TODO.
- [x] Ops dashboard canlı veri çekiyor.
- [ ] Cost ingestion ClickHouse pipeline: stub API mevcut, gerçek ClickHouse akışı TODO.

## Sprint 2 (Weeks 4-5) – **Planlandı**
- [ ] Automation workflow builder runtime sertleştirme (sandbox, Slack bildirimleri).
- [ ] Finance dashboard bütçe/forecast gelişimi (gerçek veri entegrasyonu).
- [ ] Client portal Stripe faturalar, acil GPU talep formu.

## Sprint 3 (Weeks 6-7) – **Planlandı**
- [ ] Observability: metric exporters, anomaly detection, incident timeline tamamlama.
- [ ] Agent güvenliği (mTLS, komut yetkilendirme).
- [ ] Compliance exports, RBAC genişletmesi.
- [ ] Load/chaos testleri, runbook finali.

## Risks & Mitigations
- **Integration drift**: Upstream provider APIs change; maintain adapter abstraction, contract tests.
- **Workflow sandbox security**: isolate Python actions via containers or Firecracker; enforce resource limits.
- **Data volume**: ClickHouse sizing; plan for partitioning + retention policies.
- **Temporal migration**: If Celery insufficient, evaluate Temporal in Sprint 2 with parallel spike.

## Monitoring & KPIs
- Deployment pipeline success rate, mean lead time < 2 days.
- Fleet heartbeat latency < 5s.
- Scheduler p95 latency < 2s during spikes.
- Forecast accuracy (<10% error) tracked per sprint.


_Not_: Render Moodboard Builder’e dair teslimatlar `docs/status_report.md` içinde kayıt altına alındı; bu plan Prompt Orchestrator kapsamına odaklıdır.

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
   - ✅ Farm Studio exporter + Creator Kit pipeline ship edildi (`tools/farm_studio/scripts/package_creator_kit.sh v1` → `dist/farm_creator_kit_v1.zip`); importer köprüsü `./scripts/mcx_ops.py orchestrator import-scene` ile workspace’lere sahne atıyor.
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
1. Retake kiosk screenshot set from `Projects/prompt-orchestrator-kiosk-web` (Next.js build ready).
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
