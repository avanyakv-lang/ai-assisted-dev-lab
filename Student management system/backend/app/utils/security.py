from functools import wraps
import re
import secrets

from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from app.utils.errors import ForbiddenError, ValidationFailed


def role_required(role):
    def decorator(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            from app.services.auth_service import get_current_user

            verify_jwt_in_request()
            user = get_current_user(get_jwt_identity())
            if get_jwt().get("role") != role or user.role != role:
                raise ForbiddenError("You do not have permission to access this resource")
            return function(*args, **kwargs)

        return wrapped

    return decorator


def generate_temporary_password():
    password = secrets.token_urlsafe(8)
    if not re.search(r"[A-Za-z]", password):
        password += "A"
    if not re.search(r"\d", password):
        password += "7"
    return password


def validate_password(password):
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"new_password": "Password must be 8+ characters with a letter and a number"},
        )
