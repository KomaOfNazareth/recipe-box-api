import os, hashlib, base64, hmac, sqlite3

from flask import current_app, g

# Database connection and teardown
def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE"]  # Use the config's database path for this app.
        print("CONNECTING TO DB AT:", db_path)  # Log the database path for debugging.
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row  # Return rows as dictionary-like objects for easier access.
    return g.db  # Return the request's SQLite connection.


# Password hashing and verification
def hash_password(password: str) -> str:  # Type hints document that this takes and returns text.
    # random 16-byte salt
    salt = os.urandom(16)  # A fresh random salt prevents identical passwords having identical hashes.

    # derive a key with pbkdf2_hmac
    dk = hashlib.pbkdf2_hmac(
        "sha256",  # Use SHA-256 as the underlying digest algorithm.
        password.encode("utf-8"),  # Hashing APIs take bytes, so encode the password from text.
        salt,  # Mix the random salt into the derived key.
        current_app.config["PBKDF2_ITERATIONS"],  # Repeat the work this many times to make guessing slower.
    )

    # store as: iterations$salt$hash (base64-encoded)
    return "$".join([
        str(current_app.config["PBKDF2_ITERATIONS"]),  # Convert the integer to text for storage.
        base64.b64encode(salt).decode("ascii"),  # Encode bytes as ASCII-safe text.
        base64.b64encode(dk).decode("ascii"),  # Store the derived key beside its salt/settings.
    ])


def verify_password(stored_hash: str, password: str) -> bool:  # -> bool documents a True/False result.
    try:
        # Unpack the three pieces produced by hash_password; split returns a list.
        iterations_str, salt_b64, hash_b64 = stored_hash.split("$")
        iterations = int(iterations_str)  # Convert saved text back into an integer.
        salt = base64.b64decode(salt_b64)  # Decode stored text back into bytes.
        expected_hash = base64.b64decode(hash_b64)
    except Exception:  # Malformed stored data can fail during splitting/conversion/decoding.
        return False  # Invalid saved data must not count as a matching password.

    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(dk, expected_hash)  # Compare bytes without leaking timing differences.

# Helper function to convert a recipe row to a dictionary
def recipe_to_dict(row):
    return {  # Build a plain Python dictionary that jsonify can turn into JSON.
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),  # Convert SQLite's 0/1 value into a Python boolean.
    }
