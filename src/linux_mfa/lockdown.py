from __future__ import annotations

import ctypes
import os
import subprocess
from typing import Iterable


DISPLAY_MANAGER_SERVICES = (
    "display-manager.service",
    "gdm.service",
    "lightdm.service",
    "sddm.service",
    "xdm.service",
    "lxdm.service",
)


def run_systemctl(args: list[str]) -> tuple[bool, str]:
    cmd = ["systemctl", *args]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode == 0:
        return True, ""
    return False, result.stderr.strip() or result.stdout.strip()


def detect_active_display_manager() -> str | None:
    for service in DISPLAY_MANAGER_SERVICES:
        ok, _ = run_systemctl(["is-active", "--quiet", service])
        if ok:
            return service
    return None


def stop_services(services: Iterable[str]) -> dict[str, str]:
    report: dict[str, str] = {}
    for service in services:
        ok, err = run_systemctl(["stop", service])
        report[service] = "stopped" if ok else f"failed: {err or 'unknown error'}"
    return report


def apply_lockdown(display_manager: str = "auto") -> dict[str, str]:
    services = ["getty@tty1.service"]
    if display_manager == "auto":
        dm = detect_active_display_manager()
        if dm:
            services.append(dm)
    else:
        services.append(display_manager)
    return stop_services(services)


def windows_lock_workstation() -> tuple[bool, str]:
    try:
        status = ctypes.windll.user32.LockWorkStation()
        if status != 0:
            return True, "workstation-locked"
        return False, "LockWorkStation returned failure"
    except Exception as exc:  # pragma: no cover
        return False, str(exc)


def windows_logoff() -> tuple[bool, str]:
    result = subprocess.run(
        ["shutdown", "/l"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        return True, "logoff-triggered"
    msg = result.stderr.strip() or result.stdout.strip() or "unknown error"
    return False, msg


def apply_windows_lockdown(fail_action: str = "lock") -> dict[str, str]:
    action = fail_action.lower().strip() or "lock"
    if action == "logoff":
        ok, message = windows_logoff()
        return {"windows_logoff": "ok" if ok else f"failed: {message}"}
    ok, message = windows_lock_workstation()
    return {"windows_lock": "ok" if ok else f"failed: {message}"}


def apply_platform_lockdown(
    target_platform: str,
    *,
    display_manager: str = "auto",
    windows_fail_action: str = "lock",
) -> dict[str, str]:
    platform = target_platform.lower().strip()
    if platform == "windows" or os.name == "nt":
        return apply_windows_lockdown(windows_fail_action)
    return apply_lockdown(display_manager)
