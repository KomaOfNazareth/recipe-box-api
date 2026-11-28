import sqlite3
from flask import Blueprint, app, jsonify, request, g
from .helpers import get_db, recipe_to_dict
from .auth_routes import require_auth

recipes_bp = Blueprint('recipes', __name__)

# GET endpoints
@recipes_bp.get("/")  # Register hello as the handler for HTTP GET requests to the root URL.
@require_auth  # Check the token first; the wrapper then passes control to hello().
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

@recipes_bp.get("/recipes")  # Route decorator connects this URL and method to the function below.
@require_auth  # This decorator wraps the route function to check for a valid JWT first.
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes WHERE is_public = 1 ORDER BY id").fetchall()  # Run SQL and collect all rows.
    return jsonify([recipe_to_dict(r) for r in rows])  # List comprehension converts each row, then JSON encodes the list.

@recipes_bp.get("/recipes/<int:recipe_id>")  # <int:...> captures part of the URL and converts it to an integer.
@require_auth  # Check the token first; the wrapper then passes the URL's recipe_id to this function.
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)  # ? is a placeholder; tuple binds its value safely.
    ).fetchone()  # fetchone returns the first matching row, or None if there is no match.
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))

# Create recipe
@recipes_bp.post("/recipes")  # Attach the handler to POST /recipes.
@require_auth  # Decorators apply bottom-up: this wraps the function, then @app.post registers the wrapper.
def create_recipe():
    data = request.get_json(silent=True)  # Parse JSON, returning None instead of raising on malformed input.
    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400
    if not data.get("title") or not data.get("ingredients"):  # or means either missing/empty field triggers the check.
        return jsonify({"error": "title and ingredients are required"}), 400

    db = get_db()
    try:
        cur = db.execute(  # Execute one insert; parameter values stay separate from SQL syntax.
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,  # Conditional expression: choose 1 when truthy, else 0.
                g.user_id  # Use the authenticated user's ID
            ),
        )
        db.commit()  # Save the new recipe.
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)  # lastrowid is the inserted recipe's ID.
    ).fetchone()

    return jsonify(recipe_to_dict(row)), 201

# Update recipe
@recipes_bp.patch("/recipes/<int:recipe_id>")  # PATCH usually changes selected fields on an existing resource.
@require_auth  # Check the token first; the wrapper then passes the URL's recipe_id to this function.
def update_recipe(recipe_id):
    db = get_db()
    row = db.execute(
        "SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    if row["owner_id"] != int(g.user_id) and g.role != "admin":  # Reject only when not the owner AND not an admin.
        return jsonify({"error": "You cannot update a recipe you do not own"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    fields, values = [], []  # Build SQL fragments and their bound values together, in matching order.

    for column in ("title", "ingredients", "instructions"):  # Loop through the allowed editable column names.
        if column in data:  # Membership checks whether the JSON object supplied this key.
            fields.append(f"{column} = ?")  # f-string inserts the known column name into the SQL fragment.
            values.append(data[column])  # Add its actual value for safe placeholder binding.

    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)  # Convert JSON true/false to SQLite's 1/0 convention.

    if not fields:  # An empty list is falsey, so this means no editable field was provided.
        return jsonify({"error": "nothing to update"}), 400

    values.append(recipe_id)  # Final ? placeholder identifies which recipe to update.

    db = get_db()
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values  # Join assignments with commas; bind values as a sequence.
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    if cur.rowcount == 0:  # SQLite reports zero changed rows when the ID matched no recipe.
        return jsonify({"error": "recipe not found"}), 404
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))

# Delete recipe
@recipes_bp.delete("/recipes/<int:recipe_id>")  # Register the delete handler for one integer recipe ID.
@require_auth  # Authentication wrapper runs before the handler.
def delete_recipe(recipe_id):
    db = get_db()
    row = db.execute("SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    if row["owner_id"] != int(g.user_id) and g.role != "admin":  # Allow the owner or an admin to continue.
        return jsonify({"error": "You cannot delete a recipe you do not own"}), 403

    db = get_db()
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))  # Bind the ID as a one-item tuple.
    db.commit()
