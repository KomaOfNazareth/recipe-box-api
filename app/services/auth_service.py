import jwt
from datetime import datetime, timedelta, timezone

from flask import current_app

from ..database.db import find_user_by_username, insert_user
from ..helpers import hash_password, verify_password

def create_user(username, email, password):
    password_hash = hash_password(password)
    return insert_user(username, email, password_hash)

def authenticate_user(username, password):
    user = find_user_by_username(username)
    if user is None:
        return None, "Invalid username or password"
    
    password_valid = verify_password(user["password_hash"], password)
    if not password_valid:
        return None, "Invalid username or password"
    
    payload = {  # JWT claims are ordinary dictionary entries encoded into the token.
        "sub": str(user["id"]),
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)  # UTC now plus one hour is the expiry time.
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")  # Sign claims with the shared secret.

    return token, None