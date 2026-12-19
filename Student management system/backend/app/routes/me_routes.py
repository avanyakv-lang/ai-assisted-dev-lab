from flask import Blueprint
from flask_jwt_extended import get_jwt_identity

from app.services import auth_service, student_service
from app.utils.errors import ForbiddenError
from app.utils.responses import success
from app.utils.security import role_required

me_bp = Blueprint("me", __name__)


def current_student():
    user = auth_service.get_current_user(get_jwt_identity())
    if user.student is None:
        raise ForbiddenError("A student account is required")
    return user.student


@me_bp.get("/profile")
@role_required("student")
def profile():
    return success(student_service.student_data_by_id(current_student().id))


@me_bp.get("/courses")
@role_required("student")
def courses():
    return success(student_service.student_courses(current_student()))


@me_bp.get("/attendance")
@role_required("student")
def attendance():
    return success(student_service.student_attendance(current_student()))


@me_bp.get("/marks")
@role_required("student")
def marks():
    return success(student_service.student_marks(current_student()))
