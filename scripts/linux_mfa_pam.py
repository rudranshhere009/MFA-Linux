#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from linux_mfa.challenge import run_interactive_challenge
from linux_mfa.config import DEFAULT_CONFIG_PATH


def main() -> int:
    config_path = DEFAULT_CONFIG_PATH
    if len(sys.argv) > 1:
        config_path = Path(sys.argv[1])
    result = run_interactive_challenge(config_path, target_platform="linux")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
