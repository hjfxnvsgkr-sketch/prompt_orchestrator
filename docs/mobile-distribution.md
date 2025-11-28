# Mobil ve Masaüstü Mağaza Dağıtım Planı

## Genel Yaklaşım
- Web çekirdeği: Next.js uygulaması PWA olarak paketlenecek.
- Native sarmalayıcı: Capacitor kullanılarak iOS (App Store) ve Android (Play Store) paketleri üretilecek.
- Masaüstü (Microsoft Store): PWA → Windows PWA Builder + MSIX paketleme veya Electron/Capacitor Desktop.

## Hazırlık
1. PWA gereksinimleri:
   - Manifest (`src/app/manifest.ts`) ve ikon seti
   - HTTPS zorunluluğu, responsive UI, offline fallback (TODO: service worker genişletmesi)
2. Design ekibinden logo + app icon seti (`public/icons/*` güncellenecek) – prompt brief `docs/status_report.md` ve coordination kayıtlarında.
3. API ortam değişkenleri: production Supabase/Redis/Orchestrator son noktaları

## iOS / App Store
1. `npx @capacitor/cli init render-farm-command-center` (frontend dizininde)
2. `npx cap add ios`
3. Xcode aç → bundle id, imzalama, App Store assets
4. App Store Connect metadata + App Privacy
5. Train: `npx cap sync ios` → archive & TestFlight → release

## Android / Play Store
1. `npx cap add android`
2. Android Studio → package name, ikonlar, signing config
3. Google Play Console listesi, içerik rating
4. Kapasitör PWA bridging (WebView) test → AAB upload

## Microsoft Store
- Seçenek 1: [PWABuilder.com](https://www.pwabuilder.com) ile PWA → MSIX paket
- Seçenek 2: Electron/Capacitor Desktop wrapper (TODO değerlendirme)
- Microsoft Partner Center kaydı, sertifika imzalama

## Sertifikalar & Güvenlik
- SSL: Production alanı için managed cert
- App Store/Play güvenlik soru formları → arka uç loglama, veri işleme dokümantasyonu
- API anahtarları: Vault/Doppler ile sızma riskine karşı native config

## Test Süreci
- Cihaz testleri: iOS (iPhone/iPad), Android (telefon/tablet), Windows 11
- Yük testleri (k6) + mobil ağ koşulları (3G/4G throttle)
- Crash/analytics entegrasyonları (Sentry Mobile, Firebase Crashlytics)

## TODO
- Service worker ile offline cache senaryosu
- Push bildirim stratejisi (Firebase Cloud Messaging + APNs)
- Store-specific screenshot & video üretimi
- Support/contact sayfası & in-app feedback
- Hukuki metinler (ToS, Privacy) ve localization planı
- Farm Studio Creator Kit için mağaza bağlantıları: `tools/farm_studio/scripts/package_creator_kit.sh v1` → `dist/farm_creator_kit_v1.zip` çıktısını Gumroad/Ko-fi shop’a ekle, Quickstart PDF/Markdown’ı Ko-fi postlarında referans göster.

_Not_: Render Moodboard Builder masaüstü/web uygulaması ilerlemeleri `docs/status_report.md` dosyasında özetlendi; mobil dağıtım planında değişiklik yapılmadı.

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
