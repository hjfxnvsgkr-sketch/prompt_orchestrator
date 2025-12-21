# Windows Build Notes

Checklist for win-dev-01 (Windows 10/11) to build the desktop app via `desktop/package_windows.ps1`.

## Prerequisites (one-time)
- Python 3.11 with the `py` launcher on PATH.
- .NET 8 SDK, Windows SDK, and Visual Studio Build Tools (C++ workload) so `signtool.exe` is available.
- Microsoft Edge WebView2 runtime.
- Optional signing: code-signing PFX reachable via `WINDOWS_CERT_PFX_PATH` and password stored in an env var referenced by `WINDOWS_CERT_PASSWORD_ENV` (e.g., `WINDOWS_CERT_PASSWORD`).
- Store identity envs: `WINDOWS_STORE_IDENTITY_NAME`, `WINDOWS_STORE_PUBLISHER`, optional `WINDOWS_STORE_VERSION` (default 1.0.0.0), `WINDOWS_STORE_DISPLAY_NAME`, `WINDOWS_STORE_PUBLISHER_DISPLAY_NAME`, `WINDOWS_STORE_DESCRIPTION`.

## Repo layout on the VM
- Clone or unzip to `C:\Users\azureuser\Documents\prompt_orchestrator` (or `C:\tools\prompt_orchestrator`).
- Packaging lives at `desktop/package_windows.ps1`; outputs land in `desktop/dist/windows/PromptOrchestrator`.

## Syncing from macOS
- On macOS, build the sync archive via the documented `PromptOrchestrator-repo-windows-sync.zip` workflow (desktop/README_desktop.md).
- Copy the zip to win-dev-01 (e.g., `Downloads`), then expand to `C:\Users\azureuser\Documents\prompt_orchestrator`.

## Build commands
Unsigned build (typical dev run):

```powershell
cd C:\Users\azureuser\Documents\prompt_orchestrator\tools\prompt_orchestrator
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv -SkipSign
```

Signed build (env names only; secrets stay in `~/secure_env`):

```powershell
$env:WINDOWS_CERT_PFX_PATH="<WINDOWS_CERT_PFX_PATH>"
$env:WINDOWS_CERT_PASSWORD_ENV="WINDOWS_CERT_PASSWORD"
cd C:\Users\azureuser\Documents\prompt_orchestrator\tools\prompt_orchestrator
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv
```

`-EmbedEnv` copies `~/secure_env/production.env` (if present) into `desktop/dist/windows/PromptOrchestrator\.env`.

Store packaging (after exe build, same directory):

```powershell
pwsh desktop/package_windows_store.ps1 -Version 1.0.0.0
```

## Outputs and smoke test
- Folder: `desktop/dist/windows/PromptOrchestrator`
- Zip: `desktop/dist/windows/PromptOrchestrator-windows.zip`
- MSIX: `desktop/dist/windows_store/PromptOrchestrator_1.0.0.0.msix`
- Smoke test: run `desktop/dist/windows/PromptOrchestrator/PromptOrchestrator.exe`, confirm the kiosk opens and `http://localhost:8070/health` returns `status=ok`.

## Notes
- `WINDOWS_CERT_PFX_PATH` and `WINDOWS_CERT_PASSWORD` drive signing; legacy `WINDOWS_PFX_PATH`/`WINDOWS_PFX_PASSWORD` remain a fallback only.
- Desktop FastAPI runs on `http://localhost:8070` on Windows (macOS keeps `http://localhost:8060`).
- If `signtool.exe` is missing, install the Windows SDK + VS Build Tools C++ workload on the VM.
- Partner Center: reserve app name, ensure publisher matches cert, upload MSIX, add listing (icons/screenshots/description/privacy URL), then submit.
- MSIX logos must be PNG/JPG; script uses `assets/AppIcon1024.png` for Logo/Square150x150/Square44x44 and copies it into the staging folder.

## Quick commands (win-dev-01, elevated PowerShell)

Unsigned exe + zip:

```powershell
cd "$env:USERPROFILE\Documents\prompt_orchestrator\tools\prompt_orchestrator"
pwsh desktop/package_windows.ps1 -PythonVersion 3.11 -EmbedEnv -SkipSign
```

Store MSIX (after exe build, assumes signing env vars are set):

```powershell
cd "$env:USERPROFILE\Documents\prompt_orchestrator\tools\prompt_orchestrator"
pwsh desktop/package_windows_store.ps1 -Version 1.0.0.0
```
