from __future__ import annotations

import hashlib
import hmac
import secrets


def generate_salt() -> str:
    return secrets.token_hex(16)


def normalize_answer(raw: str) -> str:
    return " ".join(raw.strip().lower().split())


def hash_answer(answer: str, salt: str) -> str:
    normalized = normalize_answer(answer).encode("utf-8")
    digest = hashlib.pbkdf2_hmac("sha256", normalized, salt.encode("utf-8"), 150_000)
    return digest.hex()


def verify_answer(answer: str, salt: str, expected_hash: str) -> bool:
    if not salt or not expected_hash:
        return False
    actual = hash_answer(answer, salt)
    return hmac.compare_digest(actual, expected_hash)
