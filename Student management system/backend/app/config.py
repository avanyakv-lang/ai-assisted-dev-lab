import os


class Config:
    def __init__(self):
        self.DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
        self.SECRET_KEY = os.getenv("SECRET_KEY")
        self.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
        self.SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///sms.db")
        self.SQLALCHEMY_TRACK_MODIFICATIONS = False
        self.CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")
        self.JWT_ACCESS_TOKEN_EXPIRES = 60 * 60


class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret-key-with-at-least-32-chars"
    JWT_SECRET_KEY = "test-jwt-secret-key-with-32-characters"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = 60 * 60
    CORS_ORIGIN = "http://localhost:5173"
