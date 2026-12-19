from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.schemas import ChangePasswordSchema, LoginSchema
from app.services import auth_service
from app.utils.responses import success

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/login")
def login():
    data = LoginSchema().load(request.get_json())
    return success(auth_service.login(data["email"], data["password"]))


@auth_bp.get("/me")
@jwt_required()
def me():
    user = auth_service.get_current_user(get_jwt_identity())
    return success(auth_service.current_user_data(user))


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    data = ChangePasswordSchema().load(request.get_json())
    user = auth_service.get_current_user(get_jwt_identity())
    return success(auth_service.change_password(
        user,
        data["current_password"],
        data["new_password"],
    ))
