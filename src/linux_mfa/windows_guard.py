from __future__ import annotations

import datetime as dt
import secrets
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from .config import DEFAULT_CONFIG_PATH, load_config, load_state, save_state, state_path_for
from .grid import build_challenge, cell_label, expected_values
from .lockdown import apply_platform_lockdown
from .security import verify_answer


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _seed_from(config: dict, state: dict) -> str:
    secret_seed = config.get("secret_seed") or secrets.token_hex(16)
    counter = int(state.get("login_counter", 0))
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    return f"{secret_seed}::{counter}::{today}"


class WindowsGuardApp:
    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or DEFAULT_CONFIG_PATH
        self.config = load_config(self.config_path)
        self.state_path = state_path_for("windows")
        self.state = load_state(self.state_path)

        self.max_attempts = max(1, int(self.config.get("max_attempts", 2)))
        self.attempts = 0
        self.labels: list[str] = []
        self.expected: list[str] = []
        self.entries: list[tk.Entry] = []

        self.root = tk.Tk()
        self.root.title("Windows MFA Guard")
        self.root.geometry("980x760")
        self.root.configure(bg="#0f172a")
        self.root.attributes("-topmost", True)

        self.state["login_counter"] = int(self.state.get("login_counter", 0)) + 1
        seed = _seed_from(self.config, self.state)
        self.challenge = build_challenge(
            int(self.config.get("grid_rows", 6)),
            int(self.config.get("grid_cols", 6)),
            int(self.config.get("challenge_cells", 3)),
            seed,
        )
        self.labels = [cell_label(r, c) for r, c in self.challenge.prompts]
        self.expected = expected_values(self.challenge.grid, self.challenge.prompts)

        self._build_ui()

    def _build_ui(self) -> None:
        wrapper = tk.Frame(self.root, bg="#0f172a")
        wrapper.pack(fill="both", expand=True, padx=24, pady=20)

        title = tk.Label(
            wrapper,
            text="Windows MFA Grid Shield",
            font=("Segoe UI", 24, "bold"),
            fg="#e2e8f0",
            bg="#0f172a",
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            wrapper,
            text="Enter requested cell values to unlock access",
            font=("Segoe UI", 12),
            fg="#94a3b8",
            bg="#0f172a",
        )
        subtitle.pack(anchor="w", pady=(2, 16))

        card = tk.Frame(wrapper, bg="#e2e8f0", bd=0, highlightthickness=0)
        card.pack(fill="x", pady=(0, 16))

        self._render_grid(card)
        self._render_question_inputs(card)

        controls = tk.Frame(wrapper, bg="#0f172a")
        controls.pack(fill="x")
        self.attempt_label = tk.Label(
            controls,
            text=f"Attempts used: {self.attempts}/{self.max_attempts}",
            font=("Segoe UI", 11),
            fg="#cbd5e1",
            bg="#0f172a",
        )
        self.attempt_label.pack(side="left")

        submit = tk.Button(
            controls,
            text="Verify Grid",
            command=self.on_submit,
            bg="#06b6d4",
            fg="#03283a",
            font=("Segoe UI", 11, "bold"),
            activebackground="#22d3ee",
            relief="flat",
            padx=16,
            pady=8,
        )
        submit.pack(side="right")

    def _render_grid(self, parent: tk.Frame) -> None:
        table = tk.Frame(parent, bg="#e2e8f0")
        table.pack(fill="x", padx=14, pady=14)

        cols = len(self.challenge.grid[0])
        rows = len(self.challenge.grid)

        tk.Label(table, text="#", bg="#e2e8f0", fg="#0f172a", font=("Consolas", 10, "bold")).grid(
            row=0, column=0, padx=4, pady=4
        )
        for c in range(cols):
            tk.Label(
                table,
                text=chr(ord("A") + c),
                bg="#e2e8f0",
                fg="#0f172a",
                font=("Consolas", 10, "bold"),
                width=4,
            ).grid(row=0, column=c + 1, padx=3, pady=3)

        for r in range(rows):
            tk.Label(
                table,
                text=str(r + 1),
                bg="#e2e8f0",
                fg="#0f172a",
                font=("Consolas", 10, "bold"),
                width=3,
            ).grid(row=r + 1, column=0, padx=2, pady=2)
            for c in range(cols):
                tk.Label(
                    table,
                    text=self.challenge.grid[r][c],
                    bg="#f8fafc",
                    fg="#0f172a",
                    font=("Consolas", 10),
                    width=4,
                    relief="solid",
                    bd=1,
                ).grid(row=r + 1, column=c + 1, padx=2, pady=2)

    def _render_question_inputs(self, parent: tk.Frame) -> None:
        prompt = tk.Label(
            parent,
            text=f"Answer in order: {', '.join(self.labels)}",
            bg="#e2e8f0",
            fg="#0f172a",
            font=("Segoe UI", 11, "bold"),
        )
        prompt.pack(anchor="w", padx=14, pady=(0, 8))

        row = tk.Frame(parent, bg="#e2e8f0")
        row.pack(fill="x", padx=14, pady=(0, 14))

        for label in self.labels:
            block = tk.Frame(row, bg="#e2e8f0")
            block.pack(side="left", padx=6)
            tk.Label(
                block,
                text=label,
                bg="#e2e8f0",
                fg="#334155",
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w")
            entry = tk.Entry(block, width=6, font=("Consolas", 12), justify="center")
            entry.pack()
            self.entries.append(entry)

    def _on_success(self, reason: str) -> None:
        self.state["last_attempt_ok"] = True
        self.state["last_failure_reason"] = ""
        self.state["last_updated"] = _now()
        save_state(self.state, self.state_path)
        messagebox.showinfo("MFA", f"Access granted ({reason}).")
        self.root.destroy()

    def _on_failure(self) -> None:
        fallback_ok = False
        if bool(self.config.get("allow_security_fallback", True)):
            question = str(self.config.get("security_question", "")).strip()
            ans_hash = str(self.config.get("security_answer_hash", ""))
            salt = str(self.config.get("security_salt", ""))
            if question and ans_hash and salt:
                answer = self._prompt_security_answer(question)
                if answer is not None:
                    fallback_ok = verify_answer(answer, salt, ans_hash)

        if fallback_ok:
            self._on_success("security-question-ok")
            return

        report = apply_platform_lockdown(
            "windows",
            windows_fail_action=str(self.config.get("windows_fail_action", "lock")),
        )
        self.state["last_attempt_ok"] = False
        self.state["last_failure_reason"] = "authentication-failed"
        self.state["last_updated"] = _now()
        save_state(self.state, self.state_path)
        messagebox.showerror("MFA", f"Access denied. Action triggered: {report}")
        self.root.destroy()

    def _prompt_security_answer(self, question: str) -> str | None:
        popup = tk.Toplevel(self.root)
        popup.title("Security Question")
        popup.geometry("420x180")
        popup.configure(bg="#f1f5f9")
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(
            popup,
            text=question,
            bg="#f1f5f9",
            fg="#0f172a",
            font=("Segoe UI", 11, "bold"),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(18, 10))

        answer_var = tk.StringVar()
        entry = tk.Entry(popup, textvariable=answer_var, width=38, show="*")
        entry.pack(padx=18, pady=(0, 12))
        entry.focus_set()

        result: dict[str, str | None] = {"answer": None}

        def submit() -> None:
            result["answer"] = answer_var.get().strip()
            popup.destroy()

        tk.Button(
            popup,
            text="Submit Answer",
            command=submit,
            bg="#0891b2",
            fg="#ffffff",
            relief="flat",
            padx=12,
            pady=6,
        ).pack(anchor="e", padx=18)

        popup.wait_window()
        return result["answer"]

    def on_submit(self) -> None:
        self.attempts += 1
        self.attempt_label.configure(text=f"Attempts used: {self.attempts}/{self.max_attempts}")
        answers = [entry.get().strip().upper() for entry in self.entries]

        if answers == self.expected:
            self._on_success("grid-ok")
            return

        if self.attempts < self.max_attempts:
            messagebox.showwarning("MFA", "Grid answers are incorrect. Try again.")
            for entry in self.entries:
                entry.delete(0, tk.END)
            return
        self._on_failure()

    def run(self) -> None:
        self.root.mainloop()


def run_guard_ui(config_path: Path | None = None) -> int:
    app = WindowsGuardApp(config_path)
    app.run()
    return 0
