"""
Handles request parsing, jsonify HTTP responses and status codes
"""
from flask import Blueprint, jsonify, request, g, current_app
from ..helpers import recipe_to_dict, review_to_dict
from .auth_routes import require_auth
from ..services.recipe_service import create_recipe_service, create_review_service, get_recipe_service, get_public_recipe_service
from ..extensions import db, cache
from ..models import Recipe
from sqlalchemy.exc import IntegrityError
import asyncio
import httpx

recipes_bp = Blueprint('recipes', __name__)

async def fetch_url(client, url):
    try:
        response = await asyncio.wait_for(
            client.get(url),
            timeout=3.0,
        )
        response.raise_for_status() # Raise an exception for HTTP errors (4xx, 5xx).
        
    except asyncio.TimeoutError:
        return {"status": "timeout", "url": url}
    
    except httpx.RequestError:
        return {"status": "fallback", "url": url}
    
    return {"status": "success", "data": response.json()}

@recipes_bp.get("/recipes/async-check")
async def async_check():
    base_url = current_app.config["SLOW_SERVICE_URL"]
    urls = [
        f"{base_url}/nutrition/eggs",
        f"{base_url}/nutrition/rice",
        f"{base_url}/nutrition/apples",
    ]    
    async with httpx.AsyncClient() as client:
        responses = await asyncio.gather(*(fetch_url(client, url) for url in urls))
        return responses

# GET endpoints
@recipes_bp.get("/")  # Register hello as the handler for HTTP GET requests to the root URL.
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

@recipes_bp.get("/recipes")  # Lists only public recipes
@cache.cached(timeout=30, key_prefix="public_recipes")
def list_recipes():
    rows = get_public_recipe_service()
    return jsonify([recipe_to_dict(r) for r in rows])  # List comprehension converts each row, then JSON encodes the list.

@recipes_bp.get("/recipes/<int:recipe_id>")  # <int:...> captures part of the URL and converts it to an integer.
def get_recipe(recipe_id):
    row = get_recipe_service(recipe_id)
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))

# Create recipe
@recipes_bp.post("/recipes")  # Attach the handler to POST /recipes.
@require_auth  # Decorators apply bottom-up: this wraps the function, then @app.post registers the wrapper.
def create_recipe():
    data = request.get_json(silent=True)  # Parse JSON, returning None instead of raising on malformed input.
    row, error, status = create_recipe_service(data, g.user_id)
    if error:
        return jsonify({"error": error}), status
    
    cache.delete(f"public_recipes")
    
    return jsonify(recipe_to_dict(row)), status

@recipes_bp.post("/recipes/<int:recipe_id>/reviews")
@require_auth
def create_review(recipe_id):
    data = request.get_json(silent=True)
    row, error, status = create_review_service(data, recipe_id, g.user_id)
    if error:
        return jsonify({"error": error}), status

    return jsonify(review_to_dict(row)), status

# Update recipe
@recipes_bp.patch("/recipes/<int:recipe_id>")  # PATCH usually changes selected fields on an existing resource.
@require_auth  # Check the token first; the wrapper then passes the URL's recipe_id to this function.
def update_recipe(recipe_id):
    recipe = Recipe.query.filter(Recipe.id == recipe_id).first()
    
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if recipe.recipe_owner.id != int(g.user_id) and g.role != "admin":  # Reject only when not the owner AND not an admin.
        return jsonify({"error": "You cannot update a recipe you do not own"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    
    editable_fields = ("title", "ingredients", "instructions", "is_public")
    
    if not any(field in data for field in editable_fields):
        return jsonify({"error": "nothing to update"}), 400
    
    for field in editable_fields:
        if field in data:
            setattr(recipe, field, data[field])
    
    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0

    try:
        db.session.commit()
    except IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    cache.delete(f"public_recipes")

    return jsonify(recipe_to_dict(recipe))

# Delete recipe
@recipes_bp.delete("/recipes/<int:recipe_id>")  # Register the delete handler for one integer recipe ID.
@require_auth  # Authentication wrapper runs before the handler.
def delete_recipe(recipe_id):
    recipe = Recipe.query.filter(Recipe.id == recipe_id).first()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if recipe.recipe_owner.id != int(g.user_id) and g.role != "admin":  # Allow the owner or an admin to continue.
        return jsonify({"error": "You cannot delete a recipe you do not own"}), 403

    db.session.delete(recipe)
    try:
        db.session.commit()
    except IntegrityError:
        return jsonify({"error": "Database error"}), 500
    
    cache.delete(f"public_recipes")
    
    return "", 204
