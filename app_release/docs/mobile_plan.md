# Mobile Plan

## Tech Stack
- Flutter (single codebase) with Flutter WebView or native HTTP client
- Shared REST client hitting orchestrator cloud endpoint
- Local SQLite cache for offline view

## Features (v1)
1. Login (API token or OAuth) – TODO design
2. Job queue overview (filters, claim, release)
3. Prompt submission (text/JSONL upload)
4. Notifications (push via Firebase/Apple)

## Roadmap
- v1: read-only + submit
- v1.5: claim/release
- v2: offline drafts, asset preview
