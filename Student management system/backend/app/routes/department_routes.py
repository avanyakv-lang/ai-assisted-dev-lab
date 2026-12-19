from flask import Blueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.services.auth_service import get_current_user
from app.services.student_service import list_departments
from app.utils.responses import success

department_bp = Blueprint("departments", __name__)


@department_bp.get("")
@jwt_required()
def departments():
    get_current_user(get_jwt_identity())
    return success(list_departments())
