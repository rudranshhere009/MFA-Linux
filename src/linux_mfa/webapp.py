from __future__ import annotations

import secrets
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from .config import DEFAULT_CONFIG_PATH, load_config, load_state, save_config, state_path_for
from .grid import build_challenge, cell_label
from .security import generate_salt, hash_answer


def create_app(config_path: Path | None = None) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = secrets.token_hex(24)
    cfg_path = config_path or DEFAULT_CONFIG_PATH

    @app.get("/")
    def dashboard():
        cfg = load_config(cfg_path)
        state = load_state(state_path_for(str(cfg.get("target_platform", "linux"))))
        sample = build_challenge(
            int(cfg["grid_rows"]),
            int(cfg["grid_cols"]),
            int(cfg["challenge_cells"]),
            secrets.token_hex(8),
        )
        labels = [cell_label(r, c) for r, c in sample.prompts]
        columns = [chr(ord("A") + idx) for idx in range(len(sample.grid[0]))]
        return render_template(
            "dashboard.html",
            config=cfg,
            state=state,
            preview_grid=sample.grid,
            preview_labels=labels,
            preview_columns=columns,
            platforms=["linux", "windows"],
            windows_fail_actions=["lock", "logoff"],
            windows_guard_modes=["desktop-ui", "cli"],
        )

    @app.post("/save")
    def save():
        cfg = load_config(cfg_path)
        target_platform = request.form.get("target_platform", "linux").strip().lower()
        cfg["target_platform"] = "windows" if target_platform == "windows" else "linux"
        cfg["grid_rows"] = max(4, min(9, int(request.form.get("grid_rows", "6"))))
        cfg["grid_cols"] = max(4, min(9, int(request.form.get("grid_cols", "6"))))
        cfg["challenge_cells"] = max(2, min(6, int(request.form.get("challenge_cells", "3"))))
        cfg["max_attempts"] = max(1, min(5, int(request.form.get("max_attempts", "2"))))
        cfg["display_manager"] = request.form.get("display_manager", "auto").strip() or "auto"
        cfg["windows_fail_action"] = request.form.get("windows_fail_action", "lock").strip() or "lock"
        cfg["windows_task_name"] = request.form.get("windows_task_name", "LinuxMFA Guard").strip() or "LinuxMFA Guard"
        cfg["windows_guard_mode"] = request.form.get("windows_guard_mode", "desktop-ui").strip() or "desktop-ui"
        cfg["security_question"] = request.form.get("security_question", "").strip()
        cfg["allow_security_fallback"] = bool(request.form.get("allow_security_fallback"))

        security_answer = request.form.get("security_answer", "").strip()
        if security_answer:
            salt = generate_salt()
            cfg["security_salt"] = salt
            cfg["security_answer_hash"] = hash_answer(security_answer, salt)

        save_config(cfg, cfg_path)
        flash("Configuration saved.", "success")
        return redirect(url_for("dashboard"))

    return app


def run() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    run()
