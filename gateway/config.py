import os

class Config:
    JWT_SECRET = os.getenv("JWT_SECRET")
    INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN")
    GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", "5000"))
    USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "http://127.0.0.1:5001")
    RECIPES_SERVICE_URL = os.getenv("RECIPES_SERVICE_URL", "http://127.0.0.1:5002")