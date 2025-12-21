[CmdletBinding()]
Param(
    [string]$Version = "1.0.0.0",
    [switch]$SkipSign
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$DesktopDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ExeDistDir = Join-Path $DesktopDir "dist/windows/PromptOrchestrator"
$ExePath = Join-Path $ExeDistDir "PromptOrchestrator.exe"

if (-not (Test-Path $ExePath)) {
    throw "Expected exe at $ExePath. Run desktop/package_windows.ps1 first."
}

$StoreRoot = Join-Path $DesktopDir "dist/windows_store"
$StageDir = Join-Path $StoreRoot "stage"
$AppDir = Join-Path $StageDir "PromptOrchestrator"
$ManifestPath = Join-Path $StageDir "AppxManifest.xml"
$MsixPath = Join-Path $StoreRoot ("PromptOrchestrator_{0}.msix" -f $Version)
$validated = $false

if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
New-Item -ItemType Directory -Path $StageDir -Force | Out-Null
New-Item -ItemType Directory -Path $AppDir -Force | Out-Null

Copy-Item "$ExeDistDir\*" $AppDir -Recurse -Force
Copy-Item (Join-Path $DesktopDir "assets") (Join-Path $AppDir "assets") -Recurse -Force

$LogoPath = Join-Path $AppDir "assets\AppIcon1024.png"
if (-not (Test-Path $LogoPath)) {
    throw "Logo not found at $LogoPath (expected PNG for MSIX visual assets)."
}

$IdentityName = $env:WINDOWS_STORE_IDENTITY_NAME
if (-not $IdentityName) { $IdentityName = "YourCompany.PromptOrchestrator" }
$Publisher = $env:WINDOWS_STORE_PUBLISHER
if (-not $Publisher) { $Publisher = "CN=Your Publisher Name" }
$DisplayName = $env:WINDOWS_STORE_DISPLAY_NAME
if (-not $DisplayName) { $DisplayName = "Prompt Orchestrator" }
$PublisherDisplayName = $env:WINDOWS_STORE_PUBLISHER_DISPLAY_NAME
if (-not $PublisherDisplayName) { $PublisherDisplayName = "Your Publisher" }
$Description = $env:WINDOWS_STORE_DESCRIPTION
if (-not $Description) { $Description = "Batch prompt orchestration tool for images & audio." }
$TimestampUrl = $env:WINDOWS_TIMESTAMP_URL
if (-not $TimestampUrl) { $TimestampUrl = "http://timestamp.digicert.com" }

$ManifestContent = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="$IdentityName"
            Publisher="$Publisher"
            Version="$Version" />
    <Properties>
    <DisplayName>$DisplayName</DisplayName>
    <PublisherDisplayName>$PublisherDisplayName</PublisherDisplayName>
    <Description>$Description</Description>
    <Logo>PromptOrchestrator\assets\AppIcon1024.png</Logo>
  </Properties>
  <Resources>
    <Resource Language="en-us" />
  </Resources>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.25398.0" />
  </Dependencies>
  <Applications>
    <Application Id="PromptOrchestrator"
                 Executable="PromptOrchestrator\PromptOrchestrator.exe"
                 EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements
        DisplayName="$DisplayName"
        Description="$Description"
        Square150x150Logo="PromptOrchestrator\assets\AppIcon1024.png"
        Square44x44Logo="PromptOrchestrator\assets\AppIcon1024.png"
        BackgroundColor="transparent" />
    </Application>
  </Applications>
  <Capabilities>
    <Capability Name="internetClient" />
  </Capabilities>
</Package>
"@

Set-Content -Path $ManifestPath -Value $ManifestContent -Encoding UTF8

function Get-SdkToolPath([string]$ToolName) {
    $roots = @(
        "C:\Program Files (x86)\Windows Kits\10\bin",
        "C:\Program Files (x86)\Windows Kits\11\bin",
        "C:\Program Files\Windows Kits\10\bin",
        "C:\Program Files\Windows Kits\11\bin"
    )
    $candidates = @()
    foreach ($root in $roots) {
        if (-not (Test-Path $root)) { continue }
        Get-ChildItem -Path $root -Directory | ForEach-Object {
            $toolPath = Join-Path $_.FullName ("x64\" + $ToolName)
            if (Test-Path $toolPath) {
                $candidates += [PSCustomObject]@{ Version = $_.Name; Path = $toolPath }
            }
        }
    }
    if (-not $candidates.Count) { throw "$ToolName not found in Windows Kits bin directories." }
    $selected = $candidates | Sort-Object Version -Descending | Select-Object -First 1
    return $selected.Path
}

$MakeAppx = Get-SdkToolPath -ToolName "makeappx.exe"
$SignTool = Get-SdkToolPath -ToolName "signtool.exe"

if (Test-Path $MsixPath) { Remove-Item $MsixPath -Force }
& $MakeAppx pack /d $StageDir /p $MsixPath /o
if ($LASTEXITCODE -ne 0) { throw "makeappx pack failed with exit code $LASTEXITCODE" }
& $MakeAppx validate /p $MsixPath
if ($LASTEXITCODE -ne 0) { throw "MSIX validation failed (exit code $LASTEXITCODE)" }
$validated = $true

$signed = $false
if (-not $SkipSign) {
    $CertPath = $env:WINDOWS_CERT_PFX_PATH
    $PasswordEnvName = $env:WINDOWS_CERT_PASSWORD_ENV
    if (-not $PasswordEnvName -or -not $CertPath) {
        Write-Warning "No signing cert configured; leaving MSIX unsigned (WINDOWS_CERT_PFX_PATH or WINDOWS_CERT_PASSWORD_ENV missing)."
    } else {
        $CertPassword = $env:$PasswordEnvName
        if (-not $CertPassword) {
            Write-Warning "Password env '$PasswordEnvName' not set; leaving MSIX unsigned."
        } else {
            & $SignTool sign /f $CertPath /p $CertPassword /tr $TimestampUrl /td sha256 /fd sha256 $MsixPath
            $signed = $true
        }
    }
} else {
    Write-Warning "Skipping MSIX signing (-SkipSign set)."
}

Write-Host "MSIX ready:"
Write-Host "  File: $MsixPath"
Write-Host "  Identity: $IdentityName"
Write-Host "  Publisher: $Publisher"
Write-Host "  Version: $Version"
Write-Host "  Signed: $signed"
Write-Host "  Validated: $validated"
