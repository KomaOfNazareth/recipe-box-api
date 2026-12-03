import jwt
from datetime import datetime, timedelta, timezone
from flask import current_app

from ..helpers import hash_password, verify_password
from ..extensions import db
from ..models import User

def create_user(username, email, password):
    password_hash = hash_password(password)
    user = User(
        username=username,
        email=email,
        password_hash=password_hash
    )
    db.session.add(user)
    db.session.commit()
    return user.id

def authenticate_user(username, password):
    user = User.query.filter(User.username == username).first()
    if user is None:
        return None, "Invalid username or password"
    
    password_valid = verify_password(user.password_hash, password)
    if not password_valid:
        return None, "Invalid username or password"
    
    payload = {  # JWT claims are ordinary dictionary entries encoded into the token.
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)  # UTC now plus one hour is the expiry time.
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")  # Sign claims with the shared secret.

    return token, None