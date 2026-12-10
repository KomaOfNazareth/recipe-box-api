import os
from pathlib import Path
class Config:
    JWT_SECRET = os.getenv("JWT_SECRET")  # Read the secret from the process environment; None if unset.
    DATABASE = os.getenv("DATABASE")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{(Path(__file__).resolve().parents[1] / os.getenv('DATABASE')).resolve()}"
    DEBUG = os.getenv("DEBUG", "").lower() == "true"
    PBKDF2_ITERATIONS = int(os.getenv("PBKDF2_ITERATIONS", 200_000))  # Default to 200,000 if not set.
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60
    RATE_LIMIT_STORAGE_URI = "memory://"
    RATELIMIT_HEADERS_ENABLED = True  # Include rate limit headers in responses for client awareness.
    SLOW_SERVICE_URL = os.getenv(
        "SLOW_SERVICE_URL",
        "http://127.0.0.1:5001",
)

    if not JWT_SECRET or not DATABASE:
        raise ValueError("JWT_SECRET and DATABASE environment variables are missing.")

class DevelopmentConfig(Config):
    pass

class TestingConfig(Config):
    DEBUG = False
    DATABASE = os.getenv("TEST_DATABASE")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.getenv('TEST_DATABASE')}"

class ProductionConfig(Config):
    DEBUG = False