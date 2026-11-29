"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

# Flask names used to build the app, access request-scoped data, and send JSON.
from flask import Flask, g
from .auth_routes import auth_bp # Import the auth blueprint and authentication decorator.
from .recipe_routes import recipes_bp  # Import the recipes blueprint.
from .db import init_db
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
    app.config.from_object(selected_config)
    init_db(app)
    app.register_blueprint(auth_bp)  # Register the auth blueprint to include its routes in the app.
    app.register_blueprint(recipes_bp)  # Register the recipes blueprint to include its routes in the app.

    @app.teardown_appcontext  # Flask calls this after an app/request context is finished.
    def close_db(exception):
        db = g.pop("db", None)  # Remove and return the connection; use None if it was never created.
        if db is not None:
            db.close()  # Release the SQLite connection when the request is done.

    return app