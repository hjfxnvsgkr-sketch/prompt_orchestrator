# V2 Studio Subscription Plan (StoreKit 2)

## Non-negotiable invariants

- Core (v1) users keep **visual + audio** lifetime access.
- Studio subscription unlocks **video + animation** only.
- BYOP remains strict: no provider lock-in.
- StoreKit must never run automatically on launch.

## Products (auto-renewable subscriptions)

Studio is **ACTIVE** if **either** product is active:

- Monthly: `com.metacortexstudio.promptorchestrator.studio.monthly`
- Yearly: `com.metacortexstudio.promptorchestrator.studio.yearly`

## Entitlements JSON contract

Refresh responses must include both IDs:

- `checked_product_ids`: monthly + yearly
- `active_product_ids`: subset of those
- `plan`: `"studio"` if any active, else `"core"`
- `ts_utc`: ISO-8601 timestamp
- `source`: `"storekit2"` or `"dev_override"`

## StoreKit execution policy

StoreKit 2 checks are invoked **only** when the user clicks:

- “Restore Purchases / Refresh Entitlements”

No StoreKit calls on app launch.

Helper entrypoint:

- `desktop/storekit_entitlements.swift` (optional compiled binary: `desktop/storekit_entitlements`)

## Dev override (local only)

Enable `PO_DEV_MODE=1`, then set:

- `PO_PLAN=studio` to force Studio
- `PO_PLAN=core` to force Core

Default remains `PO_PLAN=core`.
