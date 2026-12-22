param(
    [switch]$Setup,
    [switch]$Run,
    [switch]$Update
)

$ErrorActionPreference = "Stop"
$Repo = $PSScriptRoot
Set-Location $Repo

$ModeCount = 0
if ($Setup) { $ModeCount++ }
if ($Run) { $ModeCount++ }
if ($Update) { $ModeCount++ }
if ($ModeCount -gt 1) {
    throw "Choose only one mode: -Setup, -Run, or -Update."
}

# Keep HARRY's source and config on the pendrive. Keep Python packages on this PC.
$Python = (Get-Command py -ErrorAction SilentlyContinue)
if (-not $Python) { throw "Python Launcher not found. Install Python 3.10 on this device." }

$EncodedPath = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes($Repo))
$Key = ($EncodedPath -replace '[^a-zA-Z0-9]', '').Substring(0, 12).ToLower()
$EnvDir = Join-Path $env:LOCALAPPDATA "HARRY\venvs\$Key"
$VenvPython = Join-Path $EnvDir "Scripts\python.exe"
$Config = Join-Path $Repo "config.json"

function Initialize-Harry {
    if (-not (Test-Path $VenvPython)) {
        New-Item -ItemType Directory -Force -Path (Split-Path $EnvDir) | Out-Null
        & py -3.10 -m venv $EnvDir
        if ($LASTEXITCODE -ne 0) { throw "Could not create Python 3.10 environment." }
    }
    & $VenvPython -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
    & $VenvPython -m pip install -r (Join-Path $Repo "requirements-local.txt")
    if ($LASTEXITCODE -ne 0) { throw "HARRY dependency installation failed." }
    if (-not (Test-Path $Config)) {
        Copy-Item (Join-Path $Repo "config.example.json") $Config
    }
}

if ($Update) {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git is not installed on this device." }
    & git pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw "Git update failed. HARRY was not started." }
    Initialize-Harry
}
elseif ($Setup) {
    Initialize-Harry
}
elseif ($Run) {
    if (-not (Test-Path $VenvPython)) {
        throw "This device is not set up yet. Run: .\run.ps1 -Setup"
    }
    if (-not (Test-Path $Config)) {
        Copy-Item (Join-Path $Repo "config.example.json") $Config
    }
}
else {
    if (-not (Test-Path $VenvPython)) { Initialize-Harry }
    if (-not (Test-Path $Config)) {
        Copy-Item (Join-Path $Repo "config.example.json") $Config
    }
}

& $VenvPython (Join-Path $Repo "main.py")
if ($LASTEXITCODE -ne 0) { throw "HARRY exited with an error (code $LASTEXITCODE)." }
