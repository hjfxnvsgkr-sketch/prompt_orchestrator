# v2 Studio Subscription Plan (macOS)

## Core (v1 promise)

- Core is the one-time purchase included in the current App Store build.
- Core users keep lifetime access to **visual** and **audio** workflows.
- Core does **not** include video or animation.

## Studio (subscription)

- Studio is a future subscription tier.
- Studio unlocks **video** and **animation** only.
- If a Studio subscription expires or is cancelled, video/animation are disabled, but core visual/audio remain available.

## Implementation notes (v2-studio branch)

- Entitlements default to **CORE** when subscription status cannot be determined.
- The StoreKit 2 helper checks a single subscription product ID:
  - `com.metacortexstudio.promptorchestrator.studio.monthly` (placeholder; update when live).
- The helper lives at `desktop/storekit_entitlements.swift` and returns JSON for the app to parse.
- A dev override is available only when `PO_DEV_MODE=1` via `PO_STUDIO_ENTITLEMENT`:
  - `1` forces Studio entitlements
  - `0` forces Core entitlements
- StoreKit validation runs only when the user clicks “Restore Purchases / Refresh Entitlements”.
