import os
from pathlib import Path


class Config:
    JWT_SECRET = os.getenv("JWT_SECRET")
    DATABASE = os.getenv("USERS_DATABASE")
    DATABASE_PATH = Path(__file__).resolve().parents[1] / (DATABASE or "")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH.resolve()}"
    PORT = int(os.getenv("USERS_PORT", 5001))
    DEBUG = os.getenv("DEBUG", "").lower() == "true"
    PBKDF2_ITERATIONS = int(os.getenv("PBKDF2_ITERATIONS", 200_000))

    if not JWT_SECRET or not DATABASE:
        raise ValueError("JWT_SECRET and USERS_DATABASE environment variables are required.")


class DevelopmentConfig(Config):
    pass


class TestingConfig(Config):
    DEBUG = False
    DATABASE = os.getenv("USERS_TEST_DATABASE")
    DATABASE_PATH = Path(__file__).resolve().parents[1] / (DATABASE or "")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH.resolve()}"


class ProductionConfig(Config):
    DEBUG = False
