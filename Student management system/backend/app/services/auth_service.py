from flask import current_app
from flask_jwt_extended import create_access_token
from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User
from app.utils.errors import UnauthenticatedError, ValidationFailed
from app.utils.security import validate_password


def login(email, password):
    normalized_email = email.strip().lower()
    user = db.session.scalar(
        db.select(User).where(func.lower(User.email) == normalized_email)
    )
    if user is None or not user.is_active or not check_password_hash(user.password_hash, password):
        current_app.logger.warning("Login failed for %s", normalized_email)
        raise UnauthenticatedError("Invalid email or password")
    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role},
    )
    return {
        "access_token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "name": user.display_name,
        },
    }


def get_current_user(user_id):
    user = db.session.get(User, int(user_id))
    if user is None or not user.is_active:
        raise UnauthenticatedError("Invalid or inactive account")
    return user


def current_user_data(user):
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "name": user.display_name,
        "student_id": user.student.id if user.student else None,
    }


def change_password(user, current_password, new_password):
    validate_password(new_password)
    if not check_password_hash(user.password_hash, current_password):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"current_password": "Current password is incorrect"},
        )
    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return {"message": "Password updated"}
