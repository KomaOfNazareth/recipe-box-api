from .extensions import db

class Recipe(db.Model):
    __tablename__ = "recipes"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default='')
    category = db.Column(db.String, nullable=True)
    is_public = db.Column(db.Integer, nullable=False, default=1)
    owner_id = db.Column(db.Integer, nullable=False, default=1)
    reviews = db.relationship('Review', back_populates='recipe')

class Review(db.Model):
    __tablename__ = "reviews"
    
    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    
    recipe = db.relationship('Recipe', back_populates='reviews')
