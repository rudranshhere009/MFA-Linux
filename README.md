# Conman - The Cross platform Multi Factor Authentication Tool 🔐🌍

Conman is a cross-platform MFA project for Linux and Windows that adds an extra security layer before or during user access flow using:

- Dynamic grid-based challenge authentication 🧩
- Security question fallback ❓
- Lockdown action on authentication failure 🚫
- Modern Material-style control panel UI 🎨
- Lightweight status endpoint in PHP 📊

This repository is Python-first with a small PHP component.

## 🚀 Key Features

- Linux-first pre-display login gate on `tty1` using `systemd`
- Windows guard mode with desktop MFA UI at logon using Scheduled Task
- Dynamic grid that changes over time using seeded challenge generation
- Configurable number of attempts, grid size, and challenge cells
- Security question fallback toggle
- Platform-specific failure actions
- Admin web dashboard for policy configuration
- JSON config/state storage for simple ops and auditing

## 🧠 How Conman Works

1. A challenge grid is generated with alphanumeric values.
2. User is asked coordinate prompts like `A2`, `B4`, `C1`.
3. User must answer values in the correct order.
4. If answers fail and fallback is enabled, user can answer security question.
5. If authentication still fails:
6. Linux triggers service lockdown flow.
7. Windows triggers lock or logoff action.

## 🏗️ Project Structure

```text
MFA/
├─ pyproject.toml
├─ README.md
├─ src/
│  └─ linux_mfa/
│     ├─ __init__.py
│     ├─ cli.py
│     ├─ challenge.py
│     ├─ config.py
│     ├─ grid.py
│     ├─ lockdown.py
│     ├─ security.py
│     ├─ webapp.py
│     ├─ windows_guard.py
│     ├─ templates/
│     │  ├─ base.html
│     │  └─ dashboard.html
│     └─ static/css/style.css
├─ scripts/
│  ├─ setup_linux.sh
│  ├─ setup_windows.ps1
│  ├─ linux_mfa_gate.py
│  ├─ linux_mfa_pam.py
│  ├─ windows_mfa_guard.py
│  ├─ linux-mfa-gate.service
│  └─ create_release_zip.sh
└─ web/
   └─ status.php
```

## 📦 Requirements

- Python `>=3.10`
- Linux: `systemd`, `sudo`, `python3`, `venv`
- Windows: PowerShell (Admin), Python in PATH, Task Scheduler access
- Optional: PHP runtime/server for `web/status.php`

## ⚙️ Installation Guide

## 🐧 Linux Setup (Primary Flow)

From extracted project directory:

```bash
cd MFA
chmod +x scripts/setup_linux.sh
./scripts/setup_linux.sh
```

What setup does:

1. Copies project to `/opt/linux_mfa`
2. Creates virtual environment at `/opt/linux_mfa/.venv`
3. Installs package into venv
4. Initializes config/state directories
5. Installs tty gate runner and systemd unit
6. Enables boot-time MFA gate service

Linux important paths:

- Config: `/etc/linux_mfa/config.json`
- State: `/var/lib/linux_mfa/state.json`
- Logs dir: `/var/log/linux_mfa`
- Venv binaries: `/opt/linux_mfa/.venv/bin/`

## 🪟 Windows Setup (Extended Flow)

Open PowerShell as Administrator:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup_windows.ps1 -TaskName "LinuxMFA Guard"
```

Optional setup with security question:

```powershell
.\scripts\setup_windows.ps1 `
  -TaskName "LinuxMFA Guard" `
  -SecurityQuestion "Your fallback question?" `
  -SecurityAnswer "Your fallback answer"
```

What setup does:

1. Copies project to `C:\ProgramData\LinuxMFA\project`
2. Creates venv at `C:\ProgramData\LinuxMFA\venv`
3. Installs package
4. Initializes Windows-target config
5. Copies guard launcher
6. Registers `ONLOGON` Scheduled Task

Windows important paths:

- Config: `C:\ProgramData\LinuxMFA\config.json`
- State: `C:\ProgramData\LinuxMFA\state.json`
- Venv: `C:\ProgramData\LinuxMFA\venv`

## 🛠️ Configuration Commands

## Linux policy example

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa configure \
  --target-platform linux \
  --grid-rows 6 \
  --grid-cols 6 \
  --challenge-cells 3 \
  --max-attempts 2 \
  --display-manager auto \
  --security-question "Backup phrase?" \
  --security-answer "example answer"
```

## Windows policy example

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli configure `
  --target-platform windows `
  --grid-rows 6 `
  --grid-cols 6 `
  --challenge-cells 3 `
  --max-attempts 2 `
  --windows-fail-action lock `
  --windows-guard-mode desktop-ui `
  --windows-task-name "LinuxMFA Guard" `
  --security-question "Backup phrase?" `
  --security-answer "example answer"
```

## Disable/enable fallback

```bash
linux-mfa configure --disable-fallback
linux-mfa configure --enable-fallback
```

## 🧪 Test Commands

## Linux manual challenge test

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa challenge --platform linux
```

## Windows manual challenge test

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli challenge --platform windows
```

## Windows desktop guard UI test

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\python.exe" -m linux_mfa.cli guard-ui
```

## 🌐 Admin Web UI

Run control panel:

Linux:

```bash
sudo /opt/linux_mfa/.venv/bin/linux-mfa-web
```

Windows:

```powershell
& "C:\ProgramData\LinuxMFA\venv\Scripts\linux-mfa-web.exe"
```

Open:

- `http://127.0.0.1:5000`

UI lets you manage:

- Platform target
- Grid dimensions
- Challenge count
- Max attempts
- Linux display manager service
- Windows fail action and task mode
- Security question and fallback policy

## 🐘 PHP Status Endpoint

File:

- `web/status.php`

Reads state from:

- Linux: `/var/lib/linux_mfa/state.json`
- Windows: `C:\ProgramData\LinuxMFA\state.json`

Returns JSON including:

- `last_attempt_ok`
- `last_failure_reason`
- `login_counter`
- `last_updated`
- detected `state_file`

## 🐧 Linux Integration Details

Boot-time service:

- `scripts/linux-mfa-gate.service`

Behavior:

- Runs on `tty1`
- Invokes Conman challenge before display manager flow
- On failure, calls service lockdown logic

Optional PAM mode:

Add in PAM file (example `/etc/pam.d/common-auth`):

```text
auth required pam_exec.so expose_authtok /opt/linux_mfa/.venv/bin/python /usr/local/bin/linux_mfa_pam.py
```

## 🪟 Windows Integration Details

Current strategy:

- Scheduled Task at logon launches guard script
- Guard uses desktop UI or CLI mode
- On failure, action is:
- `lock` using `LockWorkStation`
- or `logoff` using `shutdown /l`

Important note:

- This is not a native Windows Credential Provider replacement.
- Native pre-password integration requires C++ credential provider development.

## 🧯 Troubleshooting and Error Resolution

## 1) Push rejected with `fetch first` (Git)

Error:

```text
! [rejected] main -> main (fetch first)
```

Fix:

```powershell
git fetch origin
git pull origin main --allow-unrelated-histories
git push -u origin main
```

## 2) Linux setup fails with permission denied

Cause:

- Script not executable or no `sudo`.

Fix:

```bash
chmod +x scripts/setup_linux.sh
./scripts/setup_linux.sh
```

If command still fails:

- Run from root-capable shell.
- Check `/opt` write permissions.

## 3) `python3` not found on Linux

Fix:

```bash
sudo apt update
sudo apt install -y python3 python3-venv
```

## 4) Windows script says run as Administrator

Fix:

- Open PowerShell as Admin.
- Re-run `.\scripts\setup_windows.ps1`.

## 5) Windows execution policy blocks script

Fix:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

## 6) Flask UI not opening

Checks:

- Confirm process is running.
- Verify port `5000` free.
- Test with browser: `http://127.0.0.1:5000`.

## 7) Linux boot lockout risk

Recovery tips:

- Keep SSH access enabled.
- Keep recovery/single-user boot option available.
- Test on non-production machine first.

## 8) `systemctl` actions not working

Checks:

- Verify system uses `systemd`.
- Check display manager service names:
- `gdm.service`, `lightdm.service`, `sddm.service`, etc.
- Set explicit value in config `display_manager`.

## 9) Windows task not triggering

Fix sequence:

```powershell
schtasks /Query /TN "LinuxMFA Guard"
schtasks /Run /TN "LinuxMFA Guard"
```

If missing, recreate:

```powershell
.\scripts\setup_windows.ps1 -TaskName "LinuxMFA Guard"
```

## 10) Security question never appears

Checks:

- Ensure fallback enabled.
- Ensure both question and answer hash are configured.
- Re-set answer via `linux-mfa configure --security-answer "..."`

## 🔒 Security Notes

- Security answer is stored as salted PBKDF2 hash.
- No plaintext security answer is stored.
- Challenge seed rotates by counter and date.
- Keep config and state files protected with strict permissions.
- Use HTTPS and auth if exposing web UI beyond localhost.

## 🧪 Development Setup

```bash
python -m venv .venv
.venv/Scripts/activate   # Windows
source .venv/bin/activate # Linux/macOS
pip install -U pip
pip install -e .
```

Run CLI help:

```bash
linux-mfa --help
```

Compile sanity check:

```bash
python -m compileall src scripts/linux_mfa_gate.py scripts/linux_mfa_pam.py scripts/windows_mfa_guard.py
```

## 📦 Build Zip Release

```bash
chmod +x scripts/create_release_zip.sh
./scripts/create_release_zip.sh
```

Output:

- `dist/linux-mfa-project.zip`

## 🧹 Uninstall Guide

## Linux uninstall

```bash
sudo systemctl disable linux-mfa-gate.service
sudo rm -f /etc/systemd/system/linux-mfa-gate.service
sudo rm -f /usr/local/bin/linux_mfa_gate.py
sudo rm -f /usr/local/bin/linux_mfa_pam.py
sudo rm -rf /opt/linux_mfa
sudo rm -rf /etc/linux_mfa /var/lib/linux_mfa /var/log/linux_mfa
sudo systemctl daemon-reload
```

## Windows uninstall (Admin PowerShell)

```powershell
schtasks /Delete /TN "LinuxMFA Guard" /F
Remove-Item "C:\ProgramData\LinuxMFA" -Recurse -Force
```

## ❓ FAQ

## Is this production-ready for enterprise domain login?

- Linux: suitable for controlled environments after hardening and testing.
- Windows: current mode is post-logon/startup guard, not native credential provider.

## Can I use only grid and disable fallback?

- Yes, use `--disable-fallback`.

## Can I use only fallback question and ignore grid?

- Grid always runs first in current flow.

## Can I customize UI style?

- Yes, edit `src/linux_mfa/static/css/style.css` and templates.

## 📋 Suggested Hardening Checklist

- Restrict config/state file permissions
- Run regular backup of config
- Add centralized logging
- Add alerting for repeated failures
- Put web panel behind auth proxy if remote access is needed
- Test recovery path every release cycle

## 🧾 License and Responsibility

Use responsibly. This tool modifies login flow behavior and can impact system accessibility if misconfigured. Validate in staging before production rollout. ✅

---

Built with Python + PHP by the Conman project vision 💻🔐
