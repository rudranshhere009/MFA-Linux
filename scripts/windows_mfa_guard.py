from __future__ import annotations

from pathlib import Path

from linux_mfa.challenge import run_interactive_challenge
from linux_mfa.config import DEFAULT_CONFIG_PATH, load_config
from linux_mfa.windows_guard import run_guard_ui


def main() -> int:
    config_path = Path(DEFAULT_CONFIG_PATH)
    config = load_config(config_path)
    mode = str(config.get("windows_guard_mode", "desktop-ui")).strip().lower()
    if mode == "cli":
        result = run_interactive_challenge(config_path, target_platform="windows")
        return 0 if result.ok else 1
    return run_guard_ui(config_path)


if __name__ == "__main__":
    raise SystemExit(main())
