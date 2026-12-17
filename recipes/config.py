import os
from pathlib import Path
class Config:
    JWT_SECRET = os.getenv("JWT_SECRET")  # Read the secret from the process environment; None if unset.
    INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN")
    RECIPES_DATABASE = os.getenv("RECIPES_DATABASE")
    PORT = int(os.getenv("RECIPES_PORT", "5002"))
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{(Path(__file__).resolve().parents[1] / os.getenv('RECIPES_DATABASE')).resolve()}"
    DEBUG = os.getenv("DEBUG", "").lower() == "true"
    PBKDF2_ITERATIONS = int(os.getenv("PBKDF2_ITERATIONS", 200_000))  # Default to 200,000 if not set.
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60

    if not JWT_SECRET or not RECIPES_DATABASE:
        raise ValueError("JWT_SECRET and RECIPES_DATABASE environment variables are missing.")

class DevelopmentConfig(Config):
    pass

class TestingConfig(Config):
    DEBUG = False
    DATABASE = os.getenv("RECIPES_TEST_DATABASE")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.getenv('RECIPES_TEST_DATABASE')}"

class ProductionConfig(Config):
    DEBUG = False
