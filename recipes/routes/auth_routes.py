import hmac

import jwt

from flask import request, jsonify, current_app, g
from functools import wraps


def require_auth(func):  # A decorator receives a route function and returns a replacement function.
    @wraps(func)  # Keep the route's name/docstring so Flask and debugging tools see the original.
    def wrapper(*args, **kwargs):  # *args/**kwargs forward any positional and named route arguments.
        unauthorized = jsonify({"error": "unauthorized"}), 401

        # Verify the user's bearer token before checking the internal service credential.
        auth_header = request.headers.get("Authorization")  # .get returns None when the header is absent.
        if not auth_header:
            return unauthorized

        parts = auth_header.split()  # Split "Bearer <token>" on whitespace into two pieces.
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return unauthorized

        token = parts[1]

        JWT_SECRET = current_app.config["JWT_SECRET"]  # Use the app's config for the JWT secret.
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])  # Verify signature and expiry.
        except jwt.InvalidTokenError:  # PyJWT raises this for invalid, expired, or unverifiable tokens.
            return unauthorized

        user_id = payload.get("sub")  # Dictionary .get avoids a KeyError for a missing claim.
        if user_id is None:
            return unauthorized

        role = payload.get("role")
        if role is None:
            return unauthorized

        # Compare the supplied internal token without exposing either credential in an error.
        expected_internal_token = current_app.config.get("INTERNAL_SERVICE_TOKEN")
        supplied_internal_token = request.headers.get("X-Internal-Service-Token")
        if not expected_internal_token or not supplied_internal_token:
            return unauthorized
        if not hmac.compare_digest(
            supplied_internal_token.encode("utf-8"),
            expected_internal_token.encode("utf-8"),
        ):
            return unauthorized

        # Attach identity for later authorization
        g.user_id = user_id  # Flask's g is request-scoped storage shared with this request's route.
        g.role = role

        # Hand off to the original route
        return func(*args, **kwargs)  # Call the wrapped route with its original arguments.

    return wrapper  # The decorator replaces the route function with this checked wrapper.
