from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.extensions import db, jwt
from app.utils.errors import AppError
from app.routes.health_routes import health_bp


def create_app(config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config or Config())
    if isinstance(config, dict):
        app.config.update(config)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=[app.config["CORS_ORIGIN"]])

    from app import models
    from app.routes import register_blueprints

    register_blueprints(app)
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    return app


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        payload = {"code": error.code, "message": error.message}
        if error.details is not None:
            payload["details"] = error.details
        return jsonify({"error": payload}), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Please fix the highlighted fields",
                "details": error.messages,
            }
        }), 422

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        status = error.code or 500
        code = "BAD_REQUEST" if status < 500 else "SERVER_ERROR"
        if status == 404:
            code = "NOT_FOUND"
        return jsonify({
            "error": {
                "code": code,
                "message": error.description if status < 500 else "An unexpected error occurred",
            }
        }), status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unhandled API error", exc_info=error)
        return jsonify({
            "error": {
                "code": "SERVER_ERROR",
                "message": "An unexpected error occurred",
            }
        }), 500

    @jwt.unauthorized_loader
    def handle_missing_token(_reason):
        return jsonify({
            "error": {
                "code": "UNAUTHENTICATED",
                "message": "Authentication is required",
            }
        }), 401

    @jwt.invalid_token_loader
    def handle_invalid_token(_reason):
        return jsonify({
            "error": {
                "code": "UNAUTHENTICATED",
                "message": "Invalid or expired token",
            }
        }), 401

    @jwt.expired_token_loader
    def handle_expired_token(_header, _payload):
        return jsonify({
            "error": {
                "code": "UNAUTHENTICATED",
                "message": "Invalid or expired token",
            }
        }), 401
