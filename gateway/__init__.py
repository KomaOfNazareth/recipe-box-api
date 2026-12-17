from flask import Flask
from .config import Config
from .routes import gateway_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(gateway_bp)
    return app