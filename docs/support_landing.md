# Prompt Orchestrator Desktop – Support

This page is a public-facing support / landing stub for Prompt Orchestrator Desktop (macOS + Windows).

## Product overview

Prompt Orchestrator is a desktop prompt management and routing tool. It lets you:

- Organize prompts into projects and collections.
- Send the same prompt to multiple AI models/providers.
- Compare outputs side by side, track jobs, and re-run experiments.

Supported platforms:

- macOS [MIN_MACOS_VERSION]+ (App Store build).
- Windows 10/11 (downloadable build). [TODO: adjust as needed]

## Frequently asked questions

### Which platforms are supported?

Prompt Orchestrator Desktop currently supports:

- macOS [MIN_MACOS_VERSION]+
- Windows 10/11 (x64)

### Do I need an account to use the app?

[TODO: choose one:]

- **Option A – account required:**  
  A user account is required for licensing and sync. You sign in with your email, and we use the account to keep your projects and prompts associated with your licence.

- **Option B – optional account:**  
  You can run basic local jobs without an account. An account is required for cloud sync, team features, or multi-device access.

### How are payments handled? Do you store card data?

Payments are handled by our payment provider **Stripe**.

- Card data is entered on Stripe-hosted pages; the app never sees or stores raw card numbers.
- We use Stripe only for billing and subscription/licence management.

### What happens to my prompts and outputs?

[TODO: describe real behaviour.]

Typical behaviour:

- Prompts and outputs may be stored on our backend so you can reopen projects and see job history.
- You can delete specific jobs or projects from within the product; deletion requests are propagated to our backend.
- We keep minimal logs for debugging and abuse prevention.

### Which third‑party services do you use?

We rely on a small number of third-party services:

- **Stripe** – payments and subscription/licence management.
- **Resend or equivalent transactional email provider** – account and receipt email.
- [OPTIONAL_ANALYTICS] – analytics / crash reporting (if used).

### Can I run Prompt Orchestrator offline?

The app needs an internet connection to send prompts to model providers and to sync jobs.

- Some local-only workflows may still be possible (for example queueing prompts locally), but model calls require network access. [TODO: adjust to reality]

### How do I contact support?

- Support portal: https://metacortexstudio.app/support  
- Email: support@metacortexstudio.app

## Privacy quick summary

For full details see the dedicated privacy policy: https://metacortexstudio.app/privacy *(confirm live before publishing)*

- We collect only the minimum account and billing data we need (for example email address, plan information).
- Card data is processed by Stripe and never stored in the desktop app.
- Prompts and outputs are processed to run the service and may be stored in your account history.
- We do not sell personal data or use third-party advertising SDKs inside the desktop app.
