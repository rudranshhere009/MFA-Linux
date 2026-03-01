<<<<<<< HEAD
# MFA Grid Shield (Linux + Windows, Python + small PHP)

Cross-platform MFA authentication project with:

- Dynamic grid challenge that changes by login counter and date seed.
- Security-question fallback.
- Linux boot-time gate on `tty1` before display manager.
- Windows logon guard via desktop UI + Scheduled Task.
- Material-style Flask control panel for both platforms.
- Small PHP status API (`web/status.php`).

## 1) Project Layout

- `src/linux_mfa/`: core package (challenge engine, lockdown actions, Flask web panel, Windows UI guard).
- `scripts/setup_linux.sh`: Linux setup script.
- `scripts/setup_windows.ps1`: Windows setup script.
- `scripts/linux_mfa_gate.py`: Linux `tty1` challenge runner.
- `scripts/linux-mfa-gate.service`: systemd unit.
- `scripts/windows_mfa_guard.py`: Windows guard launcher.
- `web/status.php`: state JSON status endpoint.

## 2) Linux Setup

```bash
cd MFA
chmod +x scripts/setup_linux.sh
./scripts/setup_linux.sh
```

Main install paths:

- Project: `/opt/linux_mfa`
- Venv: `/opt/linux_mfa/.venv`
- Config: `/etc/linux_mfa/config.json`
- State: `/var/lib/linux_mfa/state.json`

## 3) Windows Setup

Open PowerShell as Administrator:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_windows.ps1 -TaskName "LinuxMFA Guard"
```

Main install paths:

- Project: `C:\ProgramData\LinuxMFA\project`
- Venv: `C:\ProgramData\LinuxMFA\venv`
- Config: `C:\ProgramData\LinuxMFA\config.json`
- State: `C:\ProgramData\LinuxMFA\state.json`

The setup registers a Scheduled Task (`ONLOGON`) that starts MFA guard UI.

## 4) Configure Policy

Linux example:

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa configure \
  --target-platform linux \
  --grid-rows 6 --grid-cols 6 --challenge-cells 3 \
  --max-attempts 2 --display-manager auto \
  --security-question "Backup phrase?" --security-answer "answer"
```

Windows example:

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli configure `
  --target-platform windows `
  --windows-fail-action lock `
  --windows-guard-mode desktop-ui `
  --windows-task-name "LinuxMFA Guard" `
  --security-question "Backup phrase?" `
  --security-answer "answer"
```

## 5) Run Web Panel

Linux:

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa-web
```

Windows:

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\linux-mfa-web.exe"
```

Open: `http://127.0.0.1:5000`

## 6) Login Flow

Linux:

1. systemd runs `linux-mfa-gate.service` before display manager.
2. Grid questions shown on `tty1` (example `A2`, `B4`, `C1`).
3. After failed attempts, optional security question fallback.
4. On final failure: stop `getty@tty1` and active display manager service.

Windows:

1. Scheduled Task starts `windows_mfa_guard.py` at logon.
2. Desktop UI shows grid challenge.
3. After failed attempts, optional security question fallback.
4. On final failure: configured action (`LockWorkStation` or `shutdown /l` logoff).

## 7) Optional PAM Integration (Linux)

Add to `/etc/pam.d/common-auth` or DM PAM file:

```text
auth required pam_exec.so expose_authtok /opt/linux_mfa/.venv/bin/python /usr/local/bin/linux_mfa_pam.py
```

## 8) PHP Status Endpoint

`web/status.php` auto-detects and reads:

- Linux state: `/var/lib/linux_mfa/state.json`
- Windows state: `C:\ProgramData\LinuxMFA\state.json`

## 9) Manual Test Commands

Linux:

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa challenge --platform linux
```

Windows:

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli challenge --platform windows
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli guard-ui
```

## 10) Build Zip Release

```bash
chmod +x scripts/create_release_zip.sh
./scripts/create_release_zip.sh
```

Output: `dist/linux-mfa-project.zip`

## 11) Safety

This tool can lock/logoff users and block login paths. Test on disposable or non-production systems first, and keep recovery access available.
=======
# Conman - Multi Factor Authentication Tool
>>>>>>> 94542a7b919b0abcb6573e21d13883e7a7382941
