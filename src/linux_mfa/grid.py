from __future__ import annotations

import hashlib
import random
import string
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class GridChallenge:
    grid: list[list[str]]
    prompts: list[tuple[int, int]]


def _seed_to_int(seed: str) -> int:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return int(digest, 16)


def generate_grid(rows: int, cols: int, seed: str) -> list[list[str]]:
    alphabet = string.ascii_uppercase + string.digits
    rng = random.Random(_seed_to_int(seed))
    return [[rng.choice(alphabet) for _ in range(cols)] for _ in range(rows)]


def generate_prompts(rows: int, cols: int, count: int, seed: str) -> list[tuple[int, int]]:
    rng = random.Random(_seed_to_int(f"prompts::{seed}"))
    pool = [(row, col) for row in range(rows) for col in range(cols)]
    rng.shuffle(pool)
    return pool[:count]


def build_challenge(rows: int, cols: int, count: int, seed: str) -> GridChallenge:
    return GridChallenge(
        grid=generate_grid(rows, cols, seed),
        prompts=generate_prompts(rows, cols, count, seed),
    )


def cell_label(row: int, col: int) -> str:
    return f"{chr(ord('A') + col)}{row + 1}"


def expected_values(grid: list[list[str]], prompts: Iterable[tuple[int, int]]) -> list[str]:
    return [grid[row][col] for row, col in prompts]
