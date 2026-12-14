import os
import hashlib
import base64
import hmac

from flask import current_app


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    iterations = current_app.config["PBKDF2_ITERATIONS"]
    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return "$".join([
        str(iterations),
        base64.b64encode(salt).decode("ascii"),
        base64.b64encode(derived_key).decode("ascii"),
    ])


def verify_password(stored_hash: str, password: str) -> bool:
    try:
        iterations_text, salt_b64, hash_b64 = stored_hash.split("$")
        iterations = int(iterations_text)
        salt = base64.b64decode(salt_b64)
        expected_hash = base64.b64decode(hash_b64)
    except Exception:
        return False

    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(derived_key, expected_hash)
