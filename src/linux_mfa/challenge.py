from __future__ import annotations

import datetime as dt
import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .config import (
    DEFAULT_CONFIG_PATH,
    load_config,
    load_state,
    runtime_directories,
    state_path_for,
    save_state,
)
from .grid import build_challenge, cell_label, expected_values
from .lockdown import apply_platform_lockdown
from .security import verify_answer


InputFunc = Callable[[str], str]
PrintFunc = Callable[[str], None]


@dataclass
class ChallengeResult:
    ok: bool
    reason: str
    lockdown_report: dict[str, str]


def _print_grid(grid: list[list[str]], printer: PrintFunc) -> None:
    header = "    " + "  ".join(chr(ord("A") + idx) for idx in range(len(grid[0])))
    printer(header)
    printer("   " + "---" * len(grid[0]))
    for row_idx, row in enumerate(grid, start=1):
        values = "  ".join(row)
        printer(f"{row_idx:>2} | {values}")


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _seed_from(config: dict, state: dict) -> str:
    secret_seed = config.get("secret_seed") or secrets.token_hex(16)
    counter = int(state.get("login_counter", 0))
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    return f"{secret_seed}::{counter}::{today}"


def run_interactive_challenge(
    config_path: Path | None = None,
    *,
    target_platform: str | None = None,
    input_func: InputFunc = input,
    print_func: PrintFunc = print,
) -> ChallengeResult:
    config = load_config(config_path or DEFAULT_CONFIG_PATH)
    platform = (target_platform or str(config.get("target_platform", "linux"))).lower()
    state_path = state_path_for(platform)
    state = load_state(state_path)

    rows = int(config.get("grid_rows", 6))
    cols = int(config.get("grid_cols", 6))
    count = int(config.get("challenge_cells", 3))
    max_attempts = max(1, int(config.get("max_attempts", 2)))

    state["login_counter"] = int(state.get("login_counter", 0)) + 1
    seed = _seed_from(config, state)
    challenge = build_challenge(rows, cols, count, seed)

    title = "Windows MFA Grid Challenge" if platform == "windows" else "Linux MFA Grid Challenge"
    print_func(f"\n=== {title} ===")
    _print_grid(challenge.grid, print_func)
    labels = [cell_label(row, col) for row, col in challenge.prompts]
    print_func(f"\nAnswer these cells in order: {', '.join(labels)}")

    expected = expected_values(challenge.grid, challenge.prompts)
    attempts = 0
    while attempts < max_attempts:
        attempts += 1
        answers = []
        for label in labels:
            answers.append(input_func(f"Value at {label}: ").strip().upper())

        if answers == expected:
            state["last_attempt_ok"] = True
            state["last_failure_reason"] = ""
            state["last_updated"] = _now()
            save_state(state, state_path)
            return ChallengeResult(True, "grid-ok", {})
        print_func("Grid answer is incorrect.")
        if attempts < max_attempts:
            print_func("Try again.")

    fallback_ok = False
    if bool(config.get("allow_security_fallback", True)):
        question = str(config.get("security_question", "")).strip()
        if question and config.get("security_answer_hash") and config.get("security_salt"):
            print_func("\nSecurity question fallback enabled.")
            answer = input_func(f"{question}: ")
            fallback_ok = verify_answer(
                answer,
                str(config["security_salt"]),
                str(config["security_answer_hash"]),
            )

    if fallback_ok:
        state["last_attempt_ok"] = True
        state["last_failure_reason"] = ""
        state["last_updated"] = _now()
        save_state(state, state_path)
        return ChallengeResult(True, "security-question-ok", {})

    report = apply_platform_lockdown(
        platform,
        display_manager=str(config.get("display_manager", "auto")),
        windows_fail_action=str(config.get("windows_fail_action", "lock")),
    )
    state["last_attempt_ok"] = False
    state["last_failure_reason"] = "authentication-failed"
    state["last_updated"] = _now()
    save_state(state, state_path)
    return ChallengeResult(False, "authentication-failed", report)


def ensure_runtime_dirs(target_platform: str | None = None) -> None:
    for path in runtime_directories(target_platform):
        os.makedirs(path, exist_ok=True)
