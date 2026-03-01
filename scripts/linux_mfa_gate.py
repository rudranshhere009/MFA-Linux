#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from linux_mfa.challenge import run_interactive_challenge
from linux_mfa.config import DEFAULT_CONFIG_PATH


class TTY1IO:
    def __init__(self, path: str = "/dev/tty1") -> None:
        self.path = path
        self._handle = None

    def open(self) -> None:
        self._handle = open(self.path, "r+", encoding="utf-8", buffering=1)

    def close(self) -> None:
        if self._handle:
            self._handle.close()
            self._handle = None

    def write(self, text: str) -> None:
        if not self._handle:
            raise RuntimeError("tty handle is not open")
        self._handle.write(text + "\n")
        self._handle.flush()

    def ask(self, prompt: str) -> str:
        if not self._handle:
            raise RuntimeError("tty handle is not open")
        self._handle.write(prompt)
        self._handle.flush()
        line = self._handle.readline()
        return line.rstrip("\r\n")


def main() -> int:
    config_path = DEFAULT_CONFIG_PATH
    if len(sys.argv) > 1:
        config_path = Path(sys.argv[1])

    io = TTY1IO()
    try:
        io.open()
        result = run_interactive_challenge(
            config_path,
            target_platform="linux",
            input_func=io.ask,
            print_func=io.write,
        )
    except OSError:
        result = run_interactive_challenge(config_path, target_platform="linux")
    finally:
        io.close()

    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
