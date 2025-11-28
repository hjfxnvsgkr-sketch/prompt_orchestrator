# Mac Sync Tunnel

Canonical flow: ChatGPT pushes to `origin` → macOS LaunchAgent runs `sync_from_remote.sh` → repo rebases onto `origin/<current-branch>` → optional backend smoke test runs (`desktop/smoke_test_backend.py`).

## Install / update on macOS

Replace `USER` in the plist paths with the local username, then load via launchd.

```bash
# Local macOS zsh
cp docs/examples/com.metacortex.po-sync.plist ~/Library/LaunchAgents/com.metacortex.po-sync.plist
plutil -convert xml1 ~/Library/LaunchAgents/com.metacortex.po-sync.plist
launchctl unload ~/Library/LaunchAgents/com.metacortex.po-sync.plist 2>/dev/null || true
launchctl load ~/Library/LaunchAgents/com.metacortex.po-sync.plist
```

## How the sync script works

- Stashes dirty state as `auto-sync-YYYYMMDD-HHMMSS` (includes untracked files) so pulls never fail on local edits.
- Fetches `origin`, compares `HEAD` vs `origin/<current-branch>`, rebases if different, otherwise prints `[sync] Already up to date.`.
- Optional smoke test: if `desktop/smoke_test_backend.py` exists and `python3` is available, activates `.venv` when present and runs the test; failures only log a warning.

## Manual run and logs

```bash
# Local macOS zsh
cd ~/tools/prompt_orchestrator
./sync_from_remote.sh
tail -n 50 ~/Library/Logs/po-sync.log
tail -n 50 ~/Library/Logs/po-sync.err.log
```

LaunchAgent defaults to `StartInterval` 3600 seconds (1 hour). Adjust the integer in `~/Library/LaunchAgents/com.metacortex.po-sync.plist` to change the cadence.
