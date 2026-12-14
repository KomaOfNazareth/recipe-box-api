from flask import Flask

from .config import DevelopmentConfig, ProductionConfig, TestingConfig
from .extensions import db, limiter, migrate
from .routes.auth_routes import auth_bp


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def create_app(config_name="development"):
    app = Flask(__name__)
    selected_config = CONFIGS.get(config_name)
    if selected_config is None:
        raise ValueError(f"Unknown config name: {config_name}")

    app.config.from_object(selected_config)
    limiter.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models

    app.register_blueprint(auth_bp)
    return app
