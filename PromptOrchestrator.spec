# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_all

SPEC_PATH = Path(globals().get("__file__", "PromptOrchestrator.spec")).resolve()
REPO_ROOT = SPEC_PATH.parent
DESKTOP_DIR = REPO_ROOT / "desktop"
APP_MAIN = DESKTOP_DIR / "main.py"
KIOSK_DIR = REPO_ROOT / "kiosk"
SRC_DIR = REPO_ROOT / "src"

datas = [(str(KIOSK_DIR), "kiosk")]
binaries = []
hiddenimports = ["jobs_worker"]
pathex = [str(REPO_ROOT), str(SRC_DIR)]
if SRC_DIR.exists():
    datas.append((str(SRC_DIR), "src"))
storekit_helper = DESKTOP_DIR / "storekit_entitlements"
if storekit_helper.exists():
    datas.append((str(storekit_helper), "desktop"))
jobs_worker_path = REPO_ROOT / "jobs_worker.py"
if jobs_worker_path.exists():
    # Place worker script at app root (Resources/.)
    datas.append((str(jobs_worker_path), "."))
binaries = []
for pkg in ("tools", "fastapi", "starlette"):
    tmp_ret = collect_all(pkg)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

a = Analysis(
    [str(APP_MAIN)],
    pathex=pathex,
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PromptOrchestrator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="PromptOrchestrator",
)
app = BUNDLE(
    coll,
    name="PromptOrchestrator.app",
    icon=str(REPO_ROOT / "desktop" / "assets" / "PromptOrchestrator.icns"),
    bundle_identifier="com.metacortexstudio.PromptOrchestrator",
    info_plist={
        "CFBundleName": "PromptOrchestrator",
        "CFBundleDisplayName": "Prompt Orchestrator",
        "CFBundleIconName": "AppIcon",
        "CFBundleShortVersionString": "0.1.0",
        "CFBundleVersion": "0.1.1",
    },
)
