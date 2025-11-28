# App Store / Storefront Support Notes

## Product summary
Prompt Orchestrator is a desktop prompt management and routing tool for macOS and Windows. It helps creators and teams organize prompts into projects, send them to different AI models/providers, and compare outputs.

## Support
- Support URL: https://support.example.com
- Contact email: support@example.com
- Documentation: https://docs.example.com/prompt-orchestrator

## Privacy
- Privacy policy URL: https://example.com/privacy
- Data usage (high level):
  - Stripe is used only for payments (subscriptions/licences). The desktop app never stores raw card numbers.
  - Resend (or a similar transactional email provider) is only used for account/receipt email (no ad tracking).
  - No unnecessary personal data is stored on device; only minimal configuration and cache needed for the app.
  - The app does not embed advertising SDKs and does not show ads.

## App Review Notes (English for App Store Connect)

The following text can be pasted into the “App Review Information → Notes” field in App Store Connect.

### App overview
- [APP_NAME] is a desktop prompt management and routing tool for macOS.
- Users can organize prompts into projects, send them to different AI models/endpoints, and inspect results.
- There are no ads in the app.

### Account & login
- The app [TODO: clarify if a user account is required or optional].
- Licensing and entitlement checks are performed via our backend API at [BACKEND_API_DESCRIPTION] over HTTPS.

### Payments (Stripe)
- Payments are handled by Stripe ([STRIPE_INFO]). The macOS app does not process or store raw credit card numbers.
- Users are redirected to Stripe-hosted payment pages/components; card data is sent directly to Stripe.
- Stripe is used only for billing and subscription/licence management, not for analytics or advertising.

### Email provider (Resend or similar)
- Transactional emails (receipts, password reset, account notifications) are sent via our email provider ([RESEND_INFO]).
- We do not send unrelated marketing emails by default. [TODO: update if you plan marketing email].

### Data usage & privacy
- Prompts and responses may be sent from the desktop app to our backend API for processing and routing to selected model providers.
- Cloud calls are limited to:
  - Prompt processing and routing.
  - Licence / entitlement checks.
- Payment data is handled by Stripe; the app does not store card numbers.
- We store only the minimum user data required to operate the service (for example projects, prompts, logs). [TODO: adjust to match backend behaviour].
- On-device we store only configuration and cache data that are strictly necessary for the app to function.

### Third‑party services
- Stripe – payment processing and subscription/licence management.
- [RESEND_PROVIDER_NAME] (via Resend or a similar service) – transactional email (receipts, account email).
- [OPTIONAL_ANALYTICS] – [TODO: “No analytics SDKs are used in the macOS app.” or describe the SDK if present].

### Demo video for review
- Demo video URL: [DEMO_VIDEO_URL].
- The video shows:
  - Launching the app and opening a small project / prompt collection.
  - Sending the same prompt to multiple routes/models and comparing outputs.
  - A quick tour of the settings / worker configuration panel.
  - Closing the app after a short session.

### Support & privacy policy
- Support URL: https://support.example.com
- Contact email: support@example.com
- Privacy policy URL: https://example.com/privacy

### Test account (if required)
- Test account email: test-user@example.com
- Test account password: [TODO_TEST_PASSWORD]
