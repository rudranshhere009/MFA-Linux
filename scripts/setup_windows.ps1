param(
    [string]$InstallRoot = "$env:ProgramData\LinuxMFA",
    [string]$TaskName = "LinuxMFA Guard",
    [string]$SecurityQuestion = "",
    [string]$SecurityAnswer = ""
)

$ErrorActionPreference = "Stop"

if (-not $env:ProgramData) {
    throw "ProgramData path is not available."
}

$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).
    IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    throw "Run this script in an Administrator PowerShell."
}

$ProjectDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ProjectCopy = Join-Path $InstallRoot "project"
$VenvPath = Join-Path $InstallRoot "venv"
$PythonExe = Join-Path $VenvPath "Scripts\python.exe"
$PipExe = Join-Path $VenvPath "Scripts\pip.exe"
$GuardScript = Join-Path $InstallRoot "windows_mfa_guard.py"

Write-Host "[1/6] Preparing install root..."
New-Item -ItemType Directory -Path $InstallRoot -Force | Out-Null
if (Test-Path $ProjectCopy) {
    Remove-Item -Path $ProjectCopy -Recurse -Force
}
New-Item -ItemType Directory -Path $ProjectCopy -Force | Out-Null
Copy-Item -Path (Join-Path $ProjectDir "*") -Destination $ProjectCopy -Recurse -Force

Write-Host "[2/6] Creating virtual environment..."
python -m venv $VenvPath

Write-Host "[3/6] Installing project package..."
& $PipExe install --upgrade pip
& $PipExe install $ProjectCopy

Write-Host "[4/6] Initializing Windows config..."
& $PythonExe -m linux_mfa.cli init --platform windows
if ($SecurityQuestion -and $SecurityAnswer) {
    & $PythonExe -m linux_mfa.cli configure --target-platform windows --security-question $SecurityQuestion --security-answer $SecurityAnswer
}
& $PythonExe -m linux_mfa.cli configure --target-platform windows --windows-task-name $TaskName --windows-guard-mode desktop-ui

Write-Host "[5/6] Installing guard launcher..."
Copy-Item -Path (Join-Path $ProjectCopy "scripts\windows_mfa_guard.py") -Destination $GuardScript -Force

Write-Host "[6/6] Registering logon scheduled task..."
$taskCmd = "`"$PythonExe`" `"$GuardScript`""
schtasks /Create /SC ONLOGON /TN $TaskName /TR $taskCmd /RL HIGHEST /F | Out-Null

Write-Host ""
Write-Host "Windows MFA setup complete."
Write-Host "Task registered: $TaskName"
Write-Host "Manual run:"
Write-Host "  $taskCmd"
Write-Host "Open web panel:"
Write-Host "  & `"$VenvPath\Scripts\linux-mfa-web.exe`""
