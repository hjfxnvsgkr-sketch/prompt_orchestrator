# Render Moodboard Builder – Product & Launch Outline

## 1. UX Flow & User Journey

```
Landing Page (hero + “Build a board” CTA, pricing table, prompt pack upsell)
  ↓
Auth (magic link + Google; show free-tier quota)
  ↓
Dashboard (board cards, quota meter, upgrade CTA)
  ↓
Board Canvas (drag-drop grid, asset tray, text labels, palette picker, future alt-render placeholder)
  ↓
Export Modal (PNG via html2canvas, PDF via serverless Puppeteer; pro-only PDF toggle)
  ↓
Share Modal (public/unlisted/private, copy link, optional password for pro)
  ↓
Viewer Mode (read-only board, palette & notes sidebar, duplicate board CTA)
  ↺ Optional loops:
      • Viewer → Duplicate → Canvas with cloned state
      • Canvas → “Generate alt renders” placeholder (future Prompt Orchestrator integration)
```

**Moments of Value**
- Instant drag-and-drop layout playground tailored for GPU render outputs.
- Quick exports (PNG free, PDF pro) with consistent framing for presentations.
- Shareable board links to gather feedback or reuse layouts.
- Palette picker to align renders with brand colors.

**Plan Tier Guardrails**
- Free: 3 boards max, PNG export, public/unlisted share, watermark optional.
- Pro: Unlimited boards, password-protected sharing, PDF exports, high-res uploads, prompt pack upsell access.

## 2. Technical Design

### 2.1 Stack & Core Services
- **Frontend**: Next.js (App Router) with Tailwind CSS, Headless UI for modals, dnd-kit for drag-and-drop, Framer Motion micro-interactions.
- **State Management**: Zustand for board elements + undo/redo; TanStack Query for data fetching (boards list, user profile); React Hook Form for form inputs (share/export modals).
- **Auth & Data**: Supabase Auth (magic links + OAuth). Supabase Postgres tables with Row-Level Security protecting user-owned records. Supabase Storage (S3-compatible) for render uploads; optionally front with Cloudflare R2 later.
- **File Processing**: Client-side previews with `browser-image-compression` and palette extraction via `colorthief` before upload. Background job queue (Upstash QStash) for heavy server-side PDF renders.
- **Exports**: html2canvas on client for quick PNG snapshot; serverless API route (Playwright/Puppeteer) generating high-res PDF stored briefly in temporary bucket and streamed to client.
- **Payments**: Stripe Checkout + Billing Portal gating pro features. Webhooks via Supabase Edge Functions updating `user_plan` table.
- **Analytics & Logging**: PostHog for product analytics funnels, Sentry for runtime errors, Logflare for server logs.
- **Shareable Links**: Public boards accessible via `/board/[slug]` route. Private share uses signed JWT or password parameter validated server-side.

### 2.2 Component & Module Tree
```
app/
 ├─ layout.tsx
 ├─ page.tsx                           // Landing, pricing, CTA
 ├─ pricing/page.tsx                   // Dedicated pricing + upgrade
 ├─ dashboard/page.tsx                 // Auth-protected board list
 ├─ board/[id]/page.tsx                // Canvas shell
 ├─ board/[id]/viewer/page.tsx         // Read-only share view
 └─ api/
     ├─ export/png/route.ts            // html2canvas fallback (if needed)
     ├─ export/pdf/route.ts            // Puppeteer render
     └─ share/route.ts                 // Share token generation/validation

components/
 ├─ BoardCanvas/
 │   ├─ index.tsx                      // Canvas layout & grid snapping
 │   ├─ CanvasItem.tsx                 // Base wrapper for draggable items
 │   ├─ ImageItem.tsx                  // Resize handles, aspect lock
 │   ├─ TextItem.tsx                   // Text editing bubble
 │   ├─ Guides.tsx                     // Alignment guides overlay
 │   ├─ ControlsBar.tsx                // Zoom, snap, export, undo
 │   ├─ AssetTray.tsx                  // Upload queue + saved renders
 │   └─ AltRenderButton.tsx            // Disabled placeholder, future integration
 ├─ PalettePicker.tsx
 ├─ ShareModal.tsx
 ├─ ExportModal.tsx
 ├─ PricingNag.tsx
 ├─ UpgradeBanner.tsx
 └─ ViewerSidebar.tsx

state/
 ├─ useBoardStore.ts                   // Elements state, history stack
 └─ useUploadQueue.ts                  // Upload progress, retries

lib/
 ├─ supabaseClient.ts
 ├─ boardService.ts                    // CRUD wrappers
 ├─ exportService.ts                   // Export job orchestration
 ├─ analytics.ts                       // PostHog helpers
 └─ stripe.ts                          // Checkout sessions, portal
```

### 2.3 Data Model (Supabase)
- `profiles`: `id`, `email`, `plan`, `board_quota_used`, `stripe_customer_id`.
- `boards`: `id`, `owner_id`, `title`, `thumbnail_url`, `visibility`, `slug`, `last_opened_at`, `is_watermarked`.
- `board_elements`: `id`, `board_id`, `type` (`image`, `text`, `palette`), `payload` (JSON), `position` (x,y), `size` (w,h), `order`, `locked`.
- `uploads`: `id`, `owner_id`, `path`, `width`, `height`, `dominant_palette` (JSON), `size_bytes`.
- `share_tokens`: `id`, `board_id`, `slug`, `visibility` (`public`, `unlisted`, `private`), `password_hash`, `expires_at`.
- Future reserved tables: `alt_render_jobs` (status, prompt, orchestrator_id).

### 2.4 Key Flows
- **Board Editing**: Canvas interactions update Zustand store → debounced sync to Supabase via RPC for atomic updates → optimistic UI. Thumbnail regenerated via serverless capture on significant change.
- **Export**: User triggers ExportModal → choose format → PNG uses client capture (download) → PDF posts to `/api/export/pdf` (with board ID, zoom factor). Route fetches board data + pre-renders hidden page via Playwright, stores PDF to temp storage, streams to client. Pro plan validated server-side.
- **Sharing**: ShareModal requests signed slug → writes `share_tokens` entry → returns share URL (`/board/[slug]`). Viewer route uses slug to fetch board snapshot, gating via password if set. Duplicate action clones board via Supabase function.
- **Plan Enforcement**: Middleware on dashboard/canvas checks `plan` & `board_quota_used`. Creating >3 boards on free shows upgrade modal. PDF export, password share, high-res uploads require `plan == 'pro'`.

### 2.5 Future Proofing for Prompt Orchestrator
- Placeholder button triggers modal explaining upcoming AI-generated alternate render flow.
- Reserve Supabase function `request_alt_render(board_id, element_ids)`; currently returns “coming soon”.
- UI architecture anticipates job status toasts and result insertion into Asset Tray.

## 3. Implementation Backlog & Milestones

### Milestone 0 – Foundations (Week 0)
- Set up Next.js repo with Tailwind, TypeScript, linting, Storybook skeleton.
- Create Supabase project, configure tables & RLS, seed initial data.
- Integrate Supabase Auth + Next middleware.
- Stripe test mode setup, plan metadata, webhook receiver stub.

### Milestone 1 – MVP (Weeks 1-3)
- Responsive landing page with pricing + testimonials placeholders.
- Authenticated dashboard: list/create/delete boards, quota banner.
- BoardCanvas v1: drag-drop images, text labels, grid snapping, resizing, z-order.
- Upload pipeline with previews, palette extraction, Supabase Storage sync.
- Autosave to Supabase; board thumbnail preview (html2canvas low-res).
- PNG export (client) and basic Share link (public/unlisted).
- Free vs Pro gating (3-board limit, upgrade CTA).

### Milestone 2 – Polish (Weeks 4-5)
- Alignment guides, multi-select, keyboard shortcuts, undo/redo history.
- Palette picker with saved palettes per board.
- Export Modal enhancements (PDF via Puppeteer, background toggle, watermark management).
- Viewer Mode page with responsive layout, duplicate CTA.
- Stripe checkout flow & billing portal; plan upgrades reflected in Supabase.
- Analytics instrumentation (PostHog funnels) and error tracking (Sentry).
- Global toasts, loading skeletons, empty states.

### Milestone 3 – Launch-Ready (Week 6)
- Performance tuning (lazy loading, memoization, image optimization).
- Templates gallery for new boards + sample prompt packs showcase.
- Share password protection (pro), link expiration controls.
- In-app lifecycle emails/triggers (Resend or Supabase)
- Final QA pass, cross-browser export tests, accessibility audit.

### Milestone 4 – v1.1 Roadmap (Weeks 7-8+)
- Realtime collaboration (Supabase Realtime + presence cursors).
- Prompt pack upsell page with gated downloads + Stripe add-ons.
- Prompt Orchestrator API scaffolding (request + status poll, UI integration).
- Saved palettes library, brand kits per pro user.
- SEO/Content: blog template, knowledge base, release notes.
- Desktop capture high-res pipeline optimization (WASM image compression).

## 4. Marketing & Launch Checklist

- **Positioning & Copy**
  - Finalize hero promise: “Drop renders, ship polished moodboards in minutes.”
  - Distill feature bullets (drag-drop canvas, palette sync, export-ready).
  - Craft pricing breakdown (Free vs $9/mo Pro) with value stack.
  - Write FAQ addressing GPU workflow, export quality, team features.

- **Assets & Collateral**
  - Record GIF walkthroughs (board creation, export, sharing).
  - Capture high-resolution screenshots for landing + social.
  - Produce teaser video (30s) highlighting drag-drop workflow.
  - Compile prompt pack previews + upsell modal art.

- **Demand Generation**
  - Prep launch blog post + email newsletter announcement.
  - Schedule Product Hunt, r/Blender, GPU artist discord drops.
  - Coordinate 3-5 design partner testimonials & case studies.
  - Set referral program hooks (free extra board credit for invite).

- **Lifecycle & Support**
  - Onboarding email series (Welcome, Best Practices, Upgrade Nudge).
  - In-app coach marks for first board creation.
  - Knowledge base articles + quickstart video.
  - Support workflow (HelpScout/Zendesk), in-app feedback widget.

- **Revenue & Retention**
  - Implement upgrade nudges when quota reached or on PDF export attempt.
  - Build prompt pack add-on checkout & cross-sell in dashboard.
  - Monitor analytics funnel: landing → signup → first board → export → share → upgrade.
  - Define churn deflection flow (cancel survey, downgrade to free with archive).

## 5. Risks & Mitigations (Optional Reference)
- **Large image handling**: mitigate via client-side compression, CDN caching, background processing.
- **Serverless PDF timeouts**: queue long renders via QStash + status polling.
- **Drag-drop performance**: virtualize elements list, throttle pointer events, use Web Workers for image palette extraction.
- **Quota abuse**: enforce size limits, store plan flags in JWT, verify on server exports.
- **Future AI integration**: abstract AltRender service to swap Prompt Orchestrator endpoints without refactoring canvas logic.

---

Prepared for engineering, design, and go-to-market alignment on the Render Moodboard Builder project.

> Not: Render Farm Command Center ürünleşme çalışmaları ayrı raporlandı (`docs/progress/2025-11-02-summary.md`); moodboard builder kapsamıyla çakışmayan yeni görevler koordine edildi.
> Not (2025-11-02T19:20Z): Dashboard kota banner’ı, paylaşım/eksport toast bildirimleri, pano kopyalama ve Supabase Storage upload hattı tamamlandı; Playwright tabanlı PDF export ve hash’li paylaşım doğrulaması tamamlandı; Prompt Orchestrator API entegrasyonu sırada.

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
