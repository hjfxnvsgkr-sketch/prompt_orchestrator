# No Provider Lock-in (BYOP)

Rules:
- Keep UI labels generic: Image API Key/Endpoint, Audio API Key/Endpoint.
- Do not hardcode provider names, domains, or forced endpoints in UI or user-facing docs.
- With empty keys/endpoints, always run in safe stub mode; never crash.
- Provider calls must be optional and behind explicit env config.
- Never store real keys in the repo; use placeholders only.
