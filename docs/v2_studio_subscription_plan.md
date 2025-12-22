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
- A dev override is available via `PO_STUDIO_ENTITLEMENT`:
  - `1` forces Studio entitlements
  - `0` forces Core entitlements
- StoreKit validation is a placeholder and will be implemented in the macOS wrapper (StoreKit 2).
