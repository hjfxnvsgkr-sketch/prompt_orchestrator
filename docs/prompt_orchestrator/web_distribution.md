# Prompt Orchestrator – Web Distribution & Licensing Plan

## 1. Sales channel recommendation
- **Primary**: Gumroad (fast setup, handles EU VAT, instant file delivery).
- **Alternative**: Lemon Squeezy (managed tax + license key issuing) or Stripe Checkout + Lambda for custom flows.
- **Pricing starter idea**: USD $49 launch, move to $59 once auto-updates land. Offer supporter-tier coupon codes.

## 2. Fulfillment flow (Gumroad example)
1. Upload notarized `PromptOrchestrator.dmg` to Gumroad product.
2. Attach release notes + macOS 13+ requirement.
3. Enable license key feature; generate 20-30 complimentary keys for beta customers.
4. Configure post-purchase email with:
   - Download link (expires in 72h by default).
   - Link to support portal / docs.
   - Reminder to whitelist future update emails (`updates@metacortex.dev`).
5. Sync Gumroad sales webhook to Metacortex automation (Zapier/Make) to log seat + email to CRM/Notion.

## 3. License key roadmap
- **v1.0**: Manual verification — license CSV exported from Gumroad. Operator can request proof-of-purchase for support.
- **v1.1**: Lightweight verification endpoint (Next.js / Cloudflare Worker).
  - Request: `POST /api/licenses/verify { licenseKey, deviceId }`
  - Response: `{ status: "valid" | "revoked", plan: "lifetime" }`
  - Store hashed keys + activation count (default 2 devices per key).
  - Implementation: `Projects/prompt-orchestrator-kiosk-web/src/app/api/licenses/verify/route.ts` (Supabase tables from `supabase/migrations/0003_license_tables.sql`, env vars `LICENSE_SUPABASE_URL`, `LICENSE_SUPABASE_SERVICE_KEY`).
  - License issuance helper: `npm run license:cli -- issue --plan lifetime` (script lives under `Projects/prompt-orchestrator-kiosk-web/scripts/license-admin.mjs`; same env vars as API).
  - `.env.example` in the kiosk repo is the template for `.env.local` / `.env.production.local`; copy + fill it so CI and desktop builds can read Supabase keys without leaking them.
- **App integration**:
  - Add optional "Activate License" screen in Settings when key entry implemented.
  - Behind-the-scenes feature flag: set `PROMPT_LICENSE_ACTIVATION=1` when launching the app to expose the current stub UI.
  - Accepted prefixes during stub phase: `PO-DEMO-`, `PO-STD-`, `PO-PRO-` (see docs/prompt_orchestrator/license_verification_stub.md).
  - Grace period of 7 days before enforcement; keep offline fallback for kiosks.
- **Security considerations**: Rate-limit verify endpoint, sign responses, keep keys salted/hmac’d.

## 4. Operations
- **Release automation** (`scripts/publish_prompt_orchestrator_release.py` or `./scripts/mcx_ops.py orchestrator release`):
  1. Ensure codesign/notarization env vars are exported, then run the command; it will call `tools/prompt_orchestrator/desktop/package_dmg.sh` unless `--skip-build` is passed.
  2. Script generates a manifest (`tools/prompt_orchestrator/build/release_manifest.json`) with file size + SHA256 for logging.
  3. Provide Gumroad credentials via env (`GUMROAD_API_KEY`, `PROMPT_ORCH_GUMROAD_PRODUCT`, `PROMPT_ORCH_GUMROAD_FILE`) or CLI flags; the script performs the upload via Gumroad’s file API.
  4. Trigger ConvertKit/Gumroad broadcast once upload succeeds (still manual for now).
- **Support**: Use `help@metacortex.dev` → Freshdesk/HelpScout alias. Document refund policy (14-day guarantee).
- **Analytics**: Track key metrics in Airtable/Notion: sales, active seats, support volume.
- **Creator Kit dağıtımı**: Farm Studio export paketleri için `tools/farm_studio/scripts/package_creator_kit.sh v1` çalıştırarak `dist/farm_creator_kit_v1.zip` üretin. Zip içeriği (`dist/creator_kit/`) Gumroad/Ko-fi kayıtlarına “Farm Creator Kit” ürünü olarak eklenebilir; README + Quickstart sahnelerin Prompt Orchestrator’a nasıl import edileceğini anlatıyor.
- **Supabase migrations**: `supabase/README.md` + `scripts/license_backend/bootstrap_supabase.sh` tek komutla `supabase link` + `supabase db push` çalıştırır; `PROJECT_REF` + `SUPABASE_ACCESS_TOKEN` env’lerini verip scripti çağırmak prod/verif ortamlarını güncel tutar.
- **Worker dağıtımı**: Route-aware `jobs_worker.py` macOS/Linux’ta tek iş parçacıklı çalışıyor; AI endpoint/token’ları env’den alıyor (`LEONARDO_API_KEY`, `AUDIO_API_KEY`, `DEFAULT_AI_KEY`). `--routes image_orchestrator` gibi bayraklarla hangi servise gideceği seçilir; test için `--dry-run` kullanılabilir.

## 5. Legal & compliance notes
- Update privacy policy to describe optional license verification (device identifier usage if any).
- Add Terms of Use covering single-seat licensing, resale restrictions, refund terms.
- Ensure DMG + app include EULA (About pane link) before enforcing keys.

Keep this document alongside release checklist so sales/support stay in sync with engineering.

> Güncel CLI/durum raporları için bkz. `docs/status_report.md` ve `docs/progress_log.md`; lisans akışındaki stub → gerçek servis geçişi bu kayıtlara göre takip edilecek.

_Not_: Render Moodboard Builder tarafındaki son geliştirmeler bu dokümana ek değişiklik gerektirmedi; güncel durum `docs/status_report.md` dosyasında izleniyor.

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
