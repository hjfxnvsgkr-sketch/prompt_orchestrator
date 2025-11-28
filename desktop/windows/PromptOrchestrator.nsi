!include "MUI2.nsh"

!define APP_NAME "Prompt Orchestrator"
!define APP_PUBLISHER "MetaCortex"
!define APP_VERSION "0.1.0"
!define DIST_DIR "..\\dist\\windows\\PromptOrchestrator"
!define SETUP_OUT "..\\dist\\windows\\PromptOrchestrator_Setup.exe"
!define INSTALL_DIR "$PROGRAMFILES64\\PromptOrchestrator"
!define APP_ICON "..\\assets\\PromptOrchestrator.ico"

Name "${APP_NAME}"
OutFile "${SETUP_OUT}"
InstallDir "${INSTALL_DIR}"
InstallDirRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "InstallLocation"
ShowInstDetails show
ShowUninstDetails show
RequestExecutionLevel admin

VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey /LANG=1033 "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=1033 "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey /LANG=1033 "FileDescription" "${APP_NAME} Setup"
VIAddVersionKey /LANG=1033 "FileVersion" "${APP_VERSION}"

!define MUI_ICON "${APP_ICON}"
!define MUI_UNICON "${APP_ICON}"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"

Section "Install"
  SetOutPath "${INSTALL_DIR}"
  File /r "${DIST_DIR}\\*.*"

  CreateDirectory "$SMPROGRAMS\\Prompt Orchestrator"
  CreateShortCut "$SMPROGRAMS\\Prompt Orchestrator\\Prompt Orchestrator.lnk" "${INSTALL_DIR}\\PromptOrchestrator.exe" "" "${INSTALL_DIR}\\PromptOrchestrator.exe" 0

  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "DisplayName" "${APP_NAME}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "DisplayIcon" "${INSTALL_DIR}\\PromptOrchestrator.exe"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "Publisher" "${APP_PUBLISHER}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "URLInfoAbout" "https://metacortexstudio.app"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "HelpLink" "https://metacortexstudio.app/support"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator" "InstallLocation" "${INSTALL_DIR}"
  WriteUninstaller "${INSTALL_DIR}\\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\\Prompt Orchestrator\\Prompt Orchestrator.lnk"
  RMDir "$SMPROGRAMS\\Prompt Orchestrator"
  Delete "${INSTALL_DIR}\\Uninstall.exe"
  RMDir /r "${INSTALL_DIR}"
  DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PromptOrchestrator"
SectionEnd

; Optional: sign the installer after build
; signtool sign /f "%PO_PFX_PATH%" /p "%PO_PFX_PASSWORD%" /tr http://timestamp.sectigo.com /td sha256 /fd sha256 "${SETUP_OUT}"
