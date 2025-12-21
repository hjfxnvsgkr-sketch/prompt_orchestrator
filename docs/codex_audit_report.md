# Codex Audit Report

Date: 2025-12-21 22:31
Branch: v2-studio
Scope: recent Codex changes (last three commits) + current working tree state.

## Git Snapshot

Current branch: v2-studio

Last 20 commits (oneline):
- 9bfbfe1 Wire OpenAI image provider with stub fallback
- 89f2e0e Normalize v2 tree: add providers module, update samples and packaging/docs
- 91df319 Add core vs studio entitlement scaffolding and gate video/animation for v2 core build
- 5a252ef Add OpenAI env keys and quickstart scripts
- f623bcd Document env variable names and align config_keys with env samples
- c0125e8 Adjust VM sync runner and HTTP agent
- 1ef0985 Initial import with sync agent and tooling

Uncommitted changes (git status -sb):
- M .gitignore
- M desktop/entitlements.plist
- M kiosk/index.backup-20251126-231041.html
- M kiosk/index.backup-20251127-001005.html
- M kiosk/index.backup-20251127-010356.html
- M kiosk/index.backup-20251127-013131.html
- ?? PROJECT_TOOLS.md
- ?? data/queue_state_windows.json

Uncommitted diff summary: 6 files changed, 9 insertions(+), 26 deletions(-).
Notes: these look like runtime artifacts/backups and should remain untracked.

## Recent Changes (Files, Purpose, Risk)

Commit: 9bfbfe1 Wire OpenAI image provider with stub fallback
Files touched:
- .env.windows.example
- README.md
- desktop/README_desktop.md
- desktop/main.py
- docs/app_store_support.md
- docs/config_keys.md
- docs/tooling_index.md
- group_chat.md
- jobs_worker.py
- kiosk/index.html
- memory_sync.md
- src/prompt_orchestrator/pipeline.py
- src/prompt_orchestrator/providers.py
- tests/test_providers.py
Purpose: wire visual pipeline to env-configured image provider with stub fallback; pass Image API Key/Endpoint from kiosk to worker env; add provider tests and docs.
Risk assessment (v1 impact: YES). Provider defaults and docs mention a specific provider, which conflicts with strict BYOP rules even though stub fallback is safe.

Commit: 89f2e0e Normalize v2 tree: add providers module, update samples and packaging/docs
Files touched:
- .env.windows.example
- AGENTS.md
- PromptOrchestrator.spec
- README.md
- build_app.sh
- desktop/build_mas_pkg.sh
- desktop/package_windows.ps1
- desktop/package_windows_store.ps1
- desktop/requirements.txt
- docs/support_landing.md
- docs/windows_build_notes.md
- group_chat.md
- memory_sync.md
- requirements.txt
- requirements_desktop.txt
- samples/manifests/jobs_manifest.csv
- samples/manifests/jobs_manifest.json
- scripts/clean_samples.sh
- scripts/prepare_macos_appstore_screenshots.sh
- src/prompt_orchestrator/__init__.py
- src/prompt_orchestrator/jobs.py
- src/prompt_orchestrator/providers.py
Purpose: normalize repo layout, providers module, sample manifest rename, packaging scripts/docs.
Risk assessment (v1 impact: LOW). Mostly packaging/doc changes; providers module introduces provider-specific heuristics (risk for BYOP policy).

Commit: 91df319 Add core vs studio entitlement scaffolding and gate video/animation for v2 core build
Files touched:
- classifier.py
- client_cli.py
- desktop/README_desktop.md
- desktop/main.py
- desktop/smoke_test_backend.py
- docs/app_store_support.md
- docs/config_keys.md
- docs/tooling_index.md
- entitlements.py
- group_chat.md
- jobs_worker.py
- kiosk/index.html
- memory_sync.md
- release_manifest.json
- server.py
- src/prompt_orchestrator/classifier.py
- src/prompt_orchestrator/cli.py
- src/prompt_orchestrator/entitlements.py
- src/prompt_orchestrator/pipeline.py
- src/prompt_orchestrator/presets.py
- src/prompt_orchestrator/server.py
- tests/test_api.py
- tests/test_classifier.py
- tests/test_entitlements.py
Purpose: add core/studio entitlements and gate video/animation; keep visual/audio unchanged; add tests and docs.
Risk assessment (v1 impact: NO). Visual/audio remain enabled; video/animation are gated.

## BYOP Safety

v1 BYOP preserved: YES

Fix applied:
- Image provider calls now require an explicit endpoint + key (no default endpoint).
- Docs/tests updated to remove provider branding and provider-specific defaults.
- Audio auth no longer infers provider from endpoint; uses explicit header/scheme envs.

Previous reason (resolved):
- Image provider defaults to a provider-specific endpoint when IMAGE_AI_ENDPOINT is empty.
- Docs and tests reference a specific provider by name.
- Audio render path contains provider-domain heuristics (openai.com/elevenlabs.io).

Minimal fix applied (no refactor):
1) Removed default image endpoint fallback; provider calls only run when `IMAGE_AI_ENDPOINT` is explicitly set.
2) Removed provider names from README/app_store_support/tooling_index/tests; updated wording to be provider-agnostic.
3) Replaced endpoint heuristics in `render_audio` with explicit auth envs (`AUDIO_AUTH_HEADER`, `AUDIO_AUTH_SCHEME`).

Verification:
- tests/test_providers.py: 4 passed (Python 3.11.14)

Checklist:
- No keys -> stub
- Keys + endpoint -> real provider
- Worker Control fields optional
- No crash

## Audit Actions (This Branch)

- Added docs/NO_PROVIDER_LOCKIN.md to codify BYOP guardrails.
- Added test guardrail in tests/test_providers.py to ensure stub mode does not instantiate HTTP client when keys are empty.
- Applied BYOP-safe provider gating and docs cleanup (explicit endpoint + auth envs).

## Revert Plan

If v1 regression is detected:
- Revert in order: 9bfbfe1, 89f2e0e, 91df319.
- For image provider issues only: revert 9bfbfe1 first.
- Keep runtime artifacts/backups untracked; do not add them to commits.
