from flask import Flask, g
from .routes.auth_routes import auth_bp # Import the auth blueprint and authentication decorator.
from .routes.recipe_routes import recipes_bp  # Import the recipes blueprint.
from .extensions import db, migrate, cache, limiter
from app.config import (
    DevelopmentConfig,
    TestingConfig,
    ProductionConfig,
)

CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

def create_app(config_name="development"):
    app = Flask(__name__)
    selected_config = CONFIGS[config_name]
    if selected_config is None:
        return ValueError(f"Unknown config name: {config_name}")
    app.config.from_object(selected_config)
    limiter.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db) # Initialize Flask-Migrate with the app and database.
    cache.init_app(app)
    from . import models
    jwt_secret = app.config.get("JWT_SECRET", "")
    if not jwt_secret:
        raise RuntimeError("JWT_SECRET is not set; refusing to start")
    app.register_blueprint(auth_bp)  # Register the auth blueprint to include its routes in the app.
    app.register_blueprint(recipes_bp)  # Register the recipes blueprint to include its routes in the app.

    @app.teardown_appcontext  # Flask calls this after an app/request context is finished.
    def close_db(exception):
        db = g.pop("db", None)  # Remove and return the connection; use None if it was never created.
        if db is not None:
            db.close()  # Release the SQLite connection when the request is done.

    return app