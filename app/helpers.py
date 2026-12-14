# Helper function to convert a recipe row to a dictionary
def recipe_to_dict(row):
    return {  # Build a plain Python dictionary that jsonify can turn into JSON.
        "id": row.id,
        "title": row.title,
        "ingredients": row.ingredients,
        "instructions": row.instructions,
        "is_public": bool(row.is_public),  # Convert SQLite's 0/1 value into a Python boolean.
    }

def review_to_dict(row):
    result = {
        "id": row.id,
        "recipe_id": row.recipe_id,
        "rating": row.rating,
    }
    if row.comment is not None:
        result["comment"] = row.comment
    return result
