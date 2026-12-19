from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.schemas import StudentCreateSchema, StudentUpdateSchema
from app.services import attendance_service, mark_service, student_service
from app.utils.responses import paginated, success
from app.utils.security import role_required

student_bp = Blueprint("students", __name__)


@student_bp.get("")
@role_required("admin")
def list_students():
    items, page, per_page, total = student_service.list_students(request.args)
    return paginated(items, page, per_page, total)


@student_bp.post("")
@role_required("admin")
def create_student():
    data = StudentCreateSchema().load(request.get_json())
    student, temp_password = student_service.create_student(data)
    return success({**student, "temp_password": temp_password}, 201)


@student_bp.get("/<int:student_id>")
@role_required("admin")
def student_detail(student_id):
    return success(student_service.get_student_data(student_id))


@student_bp.put("/<int:student_id>")
@role_required("admin")
def update_student(student_id):
    data = StudentUpdateSchema().load(request.get_json())
    return success(student_service.update_student(student_id, data))


@student_bp.delete("/<int:student_id>")
@role_required("admin")
def deactivate_student(student_id):
    return success(student_service.set_student_status(student_id, active=False))


@student_bp.post("/<int:student_id>/reactivate")
@role_required("admin")
def reactivate_student(student_id):
    return success(student_service.set_student_status(student_id, active=True))


@student_bp.get("/<int:student_id>/courses")
@role_required("admin")
def student_courses(student_id):
    return success(student_service.student_courses_by_id(student_id))


@student_bp.get("/<int:student_id>/attendance-summary")
@role_required("admin")
def student_attendance_summary(student_id):
    return success(student_service.student_attendance_by_id(student_id))


@student_bp.get("/<int:student_id>/marks")
@role_required("admin")
def student_marks(student_id):
    return success(student_service.student_marks_by_id(student_id))
