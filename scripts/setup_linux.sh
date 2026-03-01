#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_ROOT="/opt/linux_mfa"
VENV_DIR="${INSTALL_ROOT}/.venv"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required."
  exit 1
fi

echo "[1/6] Preparing install root..."
sudo mkdir -p "${INSTALL_ROOT}"
sudo cp -R "${PROJECT_DIR}"/* "${INSTALL_ROOT}/"

echo "[2/6] Creating system virtual environment..."
sudo python3 -m venv "${VENV_DIR}"
sudo "${VENV_DIR}/bin/pip" install --upgrade pip

echo "[3/6] Installing Linux MFA package..."
sudo "${VENV_DIR}/bin/pip" install "${INSTALL_ROOT}"

echo "[4/6] Initializing runtime directories and config..."
sudo mkdir -p /etc/linux_mfa /var/lib/linux_mfa /var/log/linux_mfa
sudo "${VENV_DIR}/bin/linux-mfa" init --platform linux

echo "[5/6] Installing boot-time gate scripts..."
sudo install -m 0755 "${INSTALL_ROOT}/scripts/linux_mfa_gate.py" /usr/local/bin/linux_mfa_gate.py
sudo install -m 0755 "${INSTALL_ROOT}/scripts/linux_mfa_pam.py" /usr/local/bin/linux_mfa_pam.py
sudo install -m 0644 "${INSTALL_ROOT}/scripts/linux-mfa-gate.service" /etc/systemd/system/linux-mfa-gate.service

echo "[6/6] Reloading systemd and enabling MFA gate..."
sudo systemctl daemon-reload
sudo systemctl enable linux-mfa-gate.service

echo
echo "Setup complete."
echo "Configure policy:"
echo "  sudo ${VENV_DIR}/bin/linux-mfa configure --security-question \"Your question\" --security-answer \"Your answer\""
echo
echo "Run UI panel (optional):"
echo "  sudo ${VENV_DIR}/bin/linux-mfa-web"
echo
echo "Test challenge now:"
echo "  sudo ${VENV_DIR}/bin/linux-mfa challenge"
echo
echo "On next boot, linux-mfa-gate.service runs before display manager."
