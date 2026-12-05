"""
Handles recipe validation and coordination
"""
from ..models import Recipe, Review
from ..extensions import db
from sqlalchemy.exc import IntegrityError

def insert_recipe_service(title, ingredients, instructions, is_public, owner_id):
    recipe = Recipe(
        title=title,
        ingredients=ingredients,
        instructions=instructions,
        is_public=1 if is_public else 0,
        owner_id=owner_id
    )
    db.session.add(recipe)
    db.session.commit()
    return recipe

def create_recipe_service(data, user_id):
    if data is None:
        return None, "Invalid JSON", 400

    if not data.get("title") or not data.get("ingredients"):  # or means either missing/empty field triggers the check.
        return None, "title and ingredients are required", 400
    
    try:
        row = insert_recipe_service(
            data["title"],
            data["ingredients"],
            data.get("instructions", ""),
            data.get("is_public", True),
            user_id
        )
    
    except IntegrityError:
        return None, "A recipe with that title already exists", 409
    
    return row, None, 201

def get_recipe_service(recipe_id):
    query = Recipe.query
    query = query.filter(Recipe.id == recipe_id).first()
    return query

def get_public_recipe_service():
    query = Recipe.query    # Start a query for Recipe rows
    query = query.filter(Recipe.is_public == 1)    # Filter for public recipes
    query = query.order_by(Recipe.id)    # Order by recipe id
    return query.all()    # return the collection

def create_review_service(data, recipe_id, user_id):
    if not isinstance(data, dict):
        return None, "Invalid JSON", 400

    rating = data.get("rating")
    if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
        return None, "rating must be an integer from 1 through 5", 400

    comment = data.get("comment")
    if comment is not None and not isinstance(comment, str):
        return None, "comment must be a string", 400

    recipe = Recipe.query.filter(Recipe.id == recipe_id).first()
    if recipe is None:
        return None, "recipe not found", 404

    review = Review(
        recipe_id=recipe.id,
        reviewer_id=int(user_id),
        rating=rating,
        comment=comment,
    )
    db.session.add(review)
    db.session.commit()
    return review, None, 201
