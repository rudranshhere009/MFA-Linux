from __future__ import annotations

import argparse
import secrets
import sys
from pathlib import Path

from .challenge import ChallengeResult, ensure_runtime_dirs, run_interactive_challenge
from .config import DEFAULT_CONFIG_PATH, default_config, load_config, platform_key, save_config
from .security import generate_salt, hash_answer
from .windows_guard import run_guard_ui


def _cmd_init(args: argparse.Namespace) -> int:
    cfg = default_config()
    cfg["secret_seed"] = secrets.token_hex(24)
    cfg["target_platform"] = args.platform or platform_key()

    ensure_runtime_dirs(cfg["target_platform"])

    if args.security_question:
        cfg["security_question"] = args.security_question.strip()
    if args.security_answer:
        salt = generate_salt()
        cfg["security_salt"] = salt
        cfg["security_answer_hash"] = hash_answer(args.security_answer, salt)
    cfg["allow_security_fallback"] = not args.disable_fallback

    path = save_config(cfg, Path(args.config))
    print(f"Config initialized at: {path}")
    return 0


def _cmd_configure(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    if args.target_platform:
        cfg["target_platform"] = args.target_platform
        ensure_runtime_dirs(cfg["target_platform"])
    if args.grid_rows is not None:
        cfg["grid_rows"] = int(args.grid_rows)
    if args.grid_cols is not None:
        cfg["grid_cols"] = int(args.grid_cols)
    if args.challenge_cells is not None:
        cfg["challenge_cells"] = int(args.challenge_cells)
    if args.max_attempts is not None:
        cfg["max_attempts"] = int(args.max_attempts)
    if args.display_manager:
        cfg["display_manager"] = args.display_manager.strip()
    if args.windows_fail_action:
        cfg["windows_fail_action"] = args.windows_fail_action.strip()
    if args.windows_task_name:
        cfg["windows_task_name"] = args.windows_task_name.strip()
    if args.windows_guard_mode:
        cfg["windows_guard_mode"] = args.windows_guard_mode.strip()
    if args.security_question:
        cfg["security_question"] = args.security_question.strip()
    if args.security_answer:
        salt = generate_salt()
        cfg["security_salt"] = salt
        cfg["security_answer_hash"] = hash_answer(args.security_answer, salt)
    if args.disable_fallback:
        cfg["allow_security_fallback"] = False
    if args.enable_fallback:
        cfg["allow_security_fallback"] = True

    save_config(cfg, Path(args.config))
    print("Configuration updated.")
    return 0


def _cmd_challenge(args: argparse.Namespace) -> int:
    platform = args.platform or None
    result: ChallengeResult = run_interactive_challenge(Path(args.config), target_platform=platform)
    if result.ok:
        print(f"Access granted ({result.reason}).")
        return 0
    print("Access denied.")
    if result.lockdown_report:
        print("Lockdown report:")
        for service, status in result.lockdown_report.items():
            print(f" - {service}: {status}")
    return 1


def _cmd_guard_ui(args: argparse.Namespace) -> int:
    return run_guard_ui(Path(args.config))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="linux-mfa", description="Linux/Windows MFA grid challenge tool.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to config JSON file.")
    sub = parser.add_subparsers(dest="command", required=True)

    init_cmd = sub.add_parser("init", help="Initialize MFA config.")
    init_cmd.add_argument("--platform", choices=["linux", "windows"], default="")
    init_cmd.add_argument("--security-question", default="", help="Set security question.")
    init_cmd.add_argument("--security-answer", default="", help="Set security answer.")
    init_cmd.add_argument("--disable-fallback", action="store_true", help="Disable security question fallback.")
    init_cmd.set_defaults(func=_cmd_init)

    configure = sub.add_parser("configure", help="Update configuration.")
    configure.add_argument("--target-platform", choices=["linux", "windows"])
    configure.add_argument("--grid-rows", type=int)
    configure.add_argument("--grid-cols", type=int)
    configure.add_argument("--challenge-cells", type=int)
    configure.add_argument("--max-attempts", type=int)
    configure.add_argument("--display-manager", default="")
    configure.add_argument("--windows-fail-action", choices=["lock", "logoff"])
    configure.add_argument("--windows-task-name", default="")
    configure.add_argument("--windows-guard-mode", choices=["desktop-ui", "cli"])
    configure.add_argument("--security-question", default="")
    configure.add_argument("--security-answer", default="")
    configure.add_argument("--disable-fallback", action="store_true")
    configure.add_argument("--enable-fallback", action="store_true")
    configure.set_defaults(func=_cmd_configure)

    challenge = sub.add_parser("challenge", help="Run challenge now.")
    challenge.add_argument("--platform", choices=["linux", "windows"], default="")
    challenge.set_defaults(func=_cmd_challenge)

    guard_ui = sub.add_parser("guard-ui", help="Run Windows desktop MFA guard UI.")
    guard_ui.set_defaults(func=_cmd_guard_ui)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
