Param(
    [string]$PythonVersion = "3.11",
    [string]$PfxPath = $env:WINDOWS_PFX_PATH,
    [string]$PfxPassword = $env:WINDOWS_PFX_PASSWORD,
    [string]$TimestampUrl = "http://timestamp.sectigo.com",
    [switch]$SkipSign,
    [switch]$EmbedEnv,
    [string]$EnvSource = "$HOME\secure_env\production.env"
)

$ErrorActionPreference = "Stop"

$DesktopDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Resolve-Path "$DesktopDir\.."
$VenvPath = Join-Path $DesktopDir ".venv"
$AppName = "PromptOrchestrator"
$DistDir = Join-Path $DesktopDir "dist\windows"
$WorkDir = Join-Path $DesktopDir "build\windows"
$ExePath = Join-Path $DistDir "$AppName\$AppName.exe"
$ZipPath = Join-Path $DesktopDir "dist\$AppName-windows.zip"

New-Item -ItemType Directory -Path $DistDir -Force | Out-Null
New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null

& "py" "-$PythonVersion" "-m" "venv" $VenvPath

$PythonExe = Join-Path $VenvPath "Scripts\python.exe"

& $PythonExe "-m" "pip" "install" "--upgrade" "pip"
& $PythonExe "-m" "pip" "install" "-r" (Join-Path $Root "requirements.txt") "-r" (Join-Path $DesktopDir "requirements.txt") "pyinstaller"

& $PythonExe "-m" "PyInstaller" (Join-Path $DesktopDir "main.py") `
    "--paths" $Root `
    "--noconfirm" `
    "--windowed" `
    "--name" $AppName `
    "--specpath" $DesktopDir `
    "--distpath" $DistDir `
    "--workpath" $WorkDir `
    "--icon" (Join-Path $DesktopDir "assets\PromptOrchestrator.ico") `
    "--add-data" "$Root\kiosk;kiosk" `
    "--collect-all" "tools" `
    "--collect-all" "fastapi" `
    "--collect-all" "starlette"

if (-not (Test-Path $ExePath)) {
    throw "Expected exe not found at $ExePath"
}

if (-not $SkipSign) {
    if (-not $PfxPath) { throw "Set -PfxPath or WINDOWS_PFX_PATH to sign the binary." }
    if (-not (Test-Path $PfxPath)) { throw "PFX not found at $PfxPath" }
    if (-not $PfxPassword) { throw "Provide -PfxPassword or WINDOWS_PFX_PASSWORD to sign the binary." }

    signtool sign /f $PfxPath /p $PfxPassword /tr $TimestampUrl /td sha256 /fd sha256 $ExePath
    signtool verify /pa /v $ExePath
} else {
    Write-Warning "Skipping codesign; pass cert path/password or omit -SkipSign."
}

if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
Compress-Archive -Path (Join-Path $DistDir "$AppName\*") -DestinationPath $ZipPath -Force

if ($EmbedEnv -and (Test-Path $EnvSource)) {
    $TargetEnv = Join-Path $DistDir "$AppName\.env"
    Copy-Item $EnvSource $TargetEnv -Force
    Write-Host "Embedded env from $EnvSource to $TargetEnv"
} elseif ($EmbedEnv) {
    Write-Warning "EmbedEnv requested but source env not found at $EnvSource"
}

Write-Host "Windows build ready:"
Write-Host "  Exe: $ExePath"
Write-Host "  Zip: $ZipPath"
Write-Host "  Dist folder: $(Join-Path $DistDir $AppName)"
