from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def platform_key() -> str:
    return "windows" if os.name == "nt" else "linux"


def runtime_root(target_platform: str | None = None) -> Path:
    platform = (target_platform or platform_key()).lower()
    if platform == "windows":
        base = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData"))
        return base / "LinuxMFA"
    return Path("/etc/linux_mfa")


def state_root(target_platform: str | None = None) -> Path:
    platform = (target_platform or platform_key()).lower()
    if platform == "windows":
        base = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData"))
        return base / "LinuxMFA"
    return Path("/var/lib/linux_mfa")


def config_path_for(target_platform: str | None = None) -> Path:
    return runtime_root(target_platform) / "config.json"


def state_path_for(target_platform: str | None = None) -> Path:
    return state_root(target_platform) / "state.json"


DEFAULT_CONFIG_PATH = Path(
    os.environ.get("LINUX_MFA_CONFIG", str(config_path_for()))
)
DEFAULT_STATE_PATH = Path(
    os.environ.get("LINUX_MFA_STATE", str(state_path_for()))
)


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def read_json(path: Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
    if not path.exists():
        return default or {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: dict[str, Any]) -> None:
    ensure_parent(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
    tmp.replace(path)


def default_config() -> dict[str, Any]:
    return {
        "target_platform": platform_key(),
        "grid_rows": 6,
        "grid_cols": 6,
        "challenge_cells": 3,
        "security_question": "",
        "security_answer_hash": "",
        "security_salt": "",
        "allow_security_fallback": True,
        "max_attempts": 2,
        "display_manager": "auto",
        "windows_fail_action": "lock",
        "windows_task_name": "LinuxMFA Guard",
        "windows_guard_mode": "desktop-ui",
        "secret_seed": "",
    }


def load_config(path: Path | None = None) -> dict[str, Any]:
    target = path or DEFAULT_CONFIG_PATH
    config = default_config()
    config.update(read_json(target, default={}))
    return config


def save_config(payload: dict[str, Any], path: Path | None = None) -> Path:
    target = path or DEFAULT_CONFIG_PATH
    write_json(target, payload)
    return target


def load_state(path: Path | None = None) -> dict[str, Any]:
    target = path or DEFAULT_STATE_PATH
    return read_json(
        target,
        default={
            "login_counter": 0,
            "last_attempt_ok": None,
            "last_failure_reason": "",
            "last_updated": "",
        },
    )


def save_state(payload: dict[str, Any], path: Path | None = None) -> Path:
    target = path or DEFAULT_STATE_PATH
    write_json(target, payload)
    return target


def runtime_directories(target_platform: str | None = None) -> list[Path]:
    platform = (target_platform or platform_key()).lower()
    if platform == "windows":
        root = runtime_root(platform)
        return [root, root / "logs"]
    return [runtime_root(platform), state_root(platform), Path("/var/log/linux_mfa")]
