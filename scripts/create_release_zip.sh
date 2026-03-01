#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${ROOT_DIR}/dist"
NAME="linux-mfa-project"

mkdir -p "${OUT_DIR}"
rm -f "${OUT_DIR}/${NAME}.zip"

(
  cd "${ROOT_DIR}"
  zip -r "${OUT_DIR}/${NAME}.zip" . \
    -x ".git/*" \
    -x ".venv/*" \
    -x "dist/*" \
    -x "__pycache__/*" \
    -x "*.pyc"
)

echo "Created: ${OUT_DIR}/${NAME}.zip"
