[CmdletBinding()]
Param(
    [string]$PythonVersion = "3.11",
    [string]$PythonLauncher = "py",
    [switch]$SkipSign,
    [string]$CertPath = $env:WINDOWS_CERT_PFX_PATH,
    [string]$CertPasswordEnv = $env:WINDOWS_CERT_PASSWORD_ENV,
    [string]$TimestampUrl = "http://timestamp.sectigo.com",
    [switch]$EmbedEnv,
    [string]$EnvSource = (Join-Path $HOME "secure_env\production.env")
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$DesktopDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Resolve-Path "$DesktopDir\.."
$VenvPath = Join-Path $DesktopDir ".venv"
$AppName = "PromptOrchestrator"
$DistDir = Join-Path $DesktopDir "dist\windows"
$AppOutputDir = Join-Path $DistDir $AppName
$WorkDir = Join-Path $DesktopDir "build\windows"
$ExePath = Join-Path $AppOutputDir "$AppName.exe"
$ZipPath = Join-Path $DistDir "$AppName-windows.zip"
$EnvSourcePath = $EnvSource

# Clean previous outputs for a predictable build.
if (Test-Path $AppOutputDir) { Remove-Item $AppOutputDir -Recurse -Force }
if (Test-Path $WorkDir) { Remove-Item $WorkDir -Recurse -Force }
if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }

New-Item -ItemType Directory -Path $DistDir -Force | Out-Null
New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null

if (-not (Get-Command $PythonLauncher -ErrorAction SilentlyContinue)) {
    throw "Python launcher '$PythonLauncher' not found on PATH. Install Python $PythonVersion and ensure '$PythonLauncher' is available."
}

& $PythonLauncher "-$PythonVersion" "-m" "venv" $VenvPath

$PythonExe = Join-Path $VenvPath "Scripts\python.exe"

& $PythonExe "-m" "pip" "install" "--upgrade" "pip"
& $PythonExe "-m" "pip" "install" "-r" (Join-Path $Root "requirements.txt") "-r" (Join-Path $DesktopDir "requirements.txt") "pyinstaller"

& $PythonExe "-m" "PyInstaller" (Join-Path $DesktopDir "main.py") `
    "--paths" $Root `
    "--paths" (Join-Path $Root "src") `
    "--noconfirm" `
    "--windowed" `
    "--name" $AppName `
    "--specpath" $DesktopDir `
    "--distpath" $DistDir `
    "--workpath" $WorkDir `
    "--icon" (Join-Path $DesktopDir "assets\PromptOrchestrator.ico") `
    "--add-data" "$Root\kiosk;kiosk" `
    "--add-data" "$Root\data;data" `
    "--add-data" "$Root\samples;samples" `
    "--collect-all" "prompt_orchestrator" `
    "--collect-all" "tools" `
    "--collect-all" "fastapi" `
    "--collect-all" "starlette"

if (-not (Test-Path $ExePath)) {
    throw "Expected exe not found at $ExePath"
}

$ResolvedCertPath = $CertPath
if (-not $ResolvedCertPath -and $env:WINDOWS_PFX_PATH) {
    Write-Warning "WINDOWS_CERT_PFX_PATH not set; falling back to legacy WINDOWS_PFX_PATH."
    $ResolvedCertPath = $env:WINDOWS_PFX_PATH
}

$ResolvedCertPassword = $null
if ($CertPasswordEnv) {
    $ResolvedCertPassword = [Environment]::GetEnvironmentVariable($CertPasswordEnv)
    if (-not $ResolvedCertPassword) {
        throw "Env var '$CertPasswordEnv' is not set; populate it with the PFX password."
    }
} elseif ($env:WINDOWS_CERT_PASSWORD) {
    Write-Warning "Using WINDOWS_CERT_PASSWORD directly; prefer setting WINDOWS_CERT_PASSWORD_ENV to the password variable name."
    $ResolvedCertPassword = $env:WINDOWS_CERT_PASSWORD
} elseif ($env:WINDOWS_PFX_PASSWORD) {
    Write-Warning "Using legacy WINDOWS_PFX_PASSWORD; prefer WINDOWS_CERT_PASSWORD_ENV + WINDOWS_CERT_PASSWORD."
    $ResolvedCertPassword = $env:WINDOWS_PFX_PASSWORD
}

if (-not $SkipSign) {
    if (-not $ResolvedCertPath) { throw "Set WINDOWS_CERT_PFX_PATH (or use -CertPath) to sign the binary." }
    if (-not (Test-Path $ResolvedCertPath)) { throw "PFX not found at $ResolvedCertPath" }
    if (-not $ResolvedCertPassword) { throw "Set WINDOWS_CERT_PASSWORD_ENV to the env var that holds the PFX password (or use WINDOWS_CERT_PASSWORD / WINDOWS_PFX_PASSWORD for legacy)." }
    if (-not (Get-Command "signtool.exe" -ErrorAction SilentlyContinue)) {
        throw "signtool.exe not found. Install Windows SDK / Visual Studio Build Tools."
    }

    signtool sign /f $ResolvedCertPath /p $ResolvedCertPassword /tr $TimestampUrl /td sha256 /fd sha256 $ExePath
    signtool verify /pa /v $ExePath
} else {
    Write-Warning "Skipping codesign; set WINDOWS_CERT_* and omit -SkipSign to sign."
}

if ($EmbedEnv -and (Test-Path $EnvSourcePath)) {
    $TargetEnv = Join-Path $AppOutputDir ".env"
    Copy-Item $EnvSourcePath $TargetEnv -Force
    Write-Host "Embedded env from $EnvSourcePath to $TargetEnv"
} elseif ($EmbedEnv) {
    Write-Warning "EmbedEnv requested but source env not found at $EnvSourcePath"
}

Compress-Archive -Path $AppOutputDir -DestinationPath $ZipPath -Force

Write-Host "Windows build ready:"
Write-Host "  Exe: $ExePath"
Write-Host "  Zip: $ZipPath"
Write-Host "  Dist folder: $AppOutputDir"
