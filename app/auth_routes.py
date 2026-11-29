import sqlite3
import jwt

from flask import Blueprint, request, jsonify, current_app, g
from .helpers import hash_password, verify_password
from functools import wraps
from datetime import datetime, timedelta, timezone
from .db import get_db

auth_bp = Blueprint('auth', __name__)

def require_auth(func):  # A decorator receives a route function and returns a replacement function.
    @wraps(func)  # Keep the route's name/docstring so Flask and debugging tools see the original.
    def wrapper(*args, **kwargs):  # *args/**kwargs forward any positional and named route arguments.
        # Authentication Check
        auth_header = request.headers.get("Authorization")  # .get returns None when the header is absent.
        if not auth_header:
            return jsonify({"error": "Authorization token required"}), 401

        parts = auth_header.split()  # Split "Bearer <token>" on whitespace into two pieces.
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Invalid authorization header format"}), 401

        token = parts[1]

        JWT_SECRET = current_app.config["JWT_SECRET"]  # Use the app's config for the JWT secret.
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])  # Verify signature and expiry.
        except jwt.InvalidTokenError:  # PyJWT raises this for invalid, expired, or unverifiable tokens.
            return jsonify({"error": "Invalid or expired token"}), 401

        user_id = payload.get("sub")  # Dictionary .get avoids a KeyError for a missing claim.
        if user_id is None:
            return jsonify({"error": "Invalid token payload"}), 401

        role = payload.get("role")
        if role is None:
            return jsonify({"error": "Invalid token payload"}), 401

        # Attach identity for later authorization
        g.user_id = user_id  # Flask's g is request-scoped storage shared with this request's route.
        g.role = role

        # Hand off to the original route
        return func(*args, **kwargs)  # Call the wrapped route with its original arguments.

    return wrapper  # The decorator replaces the route function with this checked wrapper.

@auth_bp.post("/register")
def register_user():
        data = request.get_json()  # Parse the incoming JSON request body into Python data.

        if not data:
            return jsonify({"error": "Invalid input"}), 400

        username = data.get("username")  # Read each submitted field; .get gives None if it is absent.
        email = data.get("email")
        password = data.get("password")

        if (  # Parentheses allow this multi-line condition to be formatted clearly.
            not isinstance (username, str) or not username.strip()
            or not isinstance(email, str) or not email.strip()
            or not isinstance(password, str) or not password.strip()
        ):
            return jsonify({"error": "Invalid input"}), 400

        # Hash the password
        password_hash = hash_password(password)  # Store a derived hash, not the submitted password.

        # Insert it into the database using parameters
        db = get_db()  # Get this request's SQLite connection.
        cursor = db.cursor()  # A cursor executes SQL and exposes metadata such as lastrowid.

        try:
            cursor.execute(  # Execute SQL with values supplied separately from the SQL text.
                """
            INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (username, email, password_hash)  # Tuple values fill the three ? placeholders in order.
            )
            db.commit()  # Persist the successful insert transaction to the database file.

        except sqlite3.IntegrityError as e:  # Catch database constraint violations; "as e" keeps the error object.
            if "UNIQUE constraint failed: users.username" in str(e):
                return jsonify({"error": "username already exists"}), 409
            elif "UNIQUE constraint failed: users.email" in str(e):
                return jsonify({"error": "email already exists"}), 409
            else:
                return jsonify({"error": "database error"}), 500

        # Respond with 201 and safe fields only
        return jsonify({  # Return selected safe fields; the password hash is deliberately omitted.
            "id": cursor.lastrowid,
            "username": username,
            "email": email
        }), 201  # Flask accepts (response, status_code) as a route result.

@auth_bp.post("/login")
def user_login():
    data = request.get_json(silent=True)  # silent=True returns None for malformed JSON instead of raising.

    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    if not data.get("username") or not data.get("password"):
        return jsonify({"error": "Missing username or password"}), 400

    username = data.get("username")
    password = data.get("password")

    db = get_db()
    cursor = db.cursor()  # Create an object for executing and reading SQL query results.

    try:
        cursor.execute(  # Bind username into the query; the comma makes this a one-item tuple.
            "SELECT id, username, email, password_hash, role FROM users WHERE username = ?", (username,)
        )
        user = cursor.fetchone()
        if user is None:  # No matching account; use the same message as a bad password below.
            return jsonify({"error": "Invalid username or password"}), 401

        if not verify_password(user["password_hash"], password):
            return jsonify({"error": "Invalid username or password"}), 401

        # Successful login - issue JWT
        payload = {  # JWT claims are ordinary dictionary entries encoded into the token.
            "sub": str(user["id"]),
            "role": user["role"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=1)  # UTC now plus one hour is the expiry time.
        }
        token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")  # Sign claims with the shared secret.

        return jsonify({"token": token}), 200

    except sqlite3.Error as e:  # Catch SQLite failures from this database operation.
        return jsonify({"error": "database error"}), 500
