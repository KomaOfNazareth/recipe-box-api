"""
Handles request parsing and HTTP response creation
"""
import jwt

from flask import Blueprint, request, jsonify, current_app, g
from functools import wraps
from ..services.auth_service import authenticate_user, create_user
from ..extensions import limiter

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
@limiter.limit("5 per minute")
def register_user():
        data = request.get_json()  # Parse the incoming JSON request body into Python data.

        if not data:
            return jsonify({"error": "Invalid input"}), 400

        username = data.get("username")  # Read each submitted field; .get gives None if it is absent.
        email = data.get("email")
        password = data.get("password")
        
        if (
            not isinstance(username, str) or not username.strip()
            or not isinstance(email, str) or not email.strip()
            or not isinstance (password, str) or not password.strip()
        ):
            return jsonify({"error": "Invalid input"}), 400

        user_id = create_user(username, email, password)

        # Respond with 201 and safe fields only
        return jsonify({  # Return selected safe fields; the password hash is deliberately omitted.
            "id": user_id,
            "username": username,
            "email": email
        }), 201  # Flask accepts (response, status_code) as a route result.

@auth_bp.post("/login")
@limiter.limit("5 per minute")
def user_login():
    data = request.get_json(silent=True)  # silent=True returns None for malformed JSON instead of raising.

    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    if not data.get("username") or not data.get("password"):
        return jsonify({"error": "Missing username or password"}), 400

    username = data.get("username")
    password = data.get("password")

    token, error = authenticate_user(username, password)
    if error:
        return jsonify({"error": error}), 401

    return jsonify({"token": token}), 200