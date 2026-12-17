from flask import Blueprint, jsonify, request
from ..extensions import limiter
from ..services.auth_service import authenticate_user, create_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.get("/status")
def service_status():
    return jsonify({
        "service": "users",
        "status": "ok"
        }), 200

@auth_bp.post("/register")
@limiter.limit("5 per minute")
def register_user():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid input"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if (
        not isinstance(username, str) or not username.strip()
        or not isinstance(email, str) or not email.strip()
        or not isinstance(password, str) or not password.strip()
    ):
        return jsonify({"error": "Invalid input"}), 400

    user_id = create_user(username, email, password)
    return jsonify({
        "id": user_id,
        "username": username,
        "email": email,
    }), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def user_login():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    token, error = authenticate_user(username, password)
    if error:
        return jsonify({"error": error}), 401

    return jsonify({"token": token}), 200
