from flask import Blueprint, request

from app.schemas import EnrollmentSchema
from app.services.course_service import enroll_student, unenroll
from app.utils.responses import success
from app.utils.security import role_required

enrollment_bp = Blueprint("enrollments", __name__)


@enrollment_bp.post("")
@role_required("admin")
def enroll():
    data = EnrollmentSchema().load(request.get_json())
    return success(enroll_student(data["student_id"], data["course_id"]), 201)


@enrollment_bp.delete("/<int:enrollment_id>")
@role_required("admin")
def remove_enrollment(enrollment_id):
    return success(unenroll(enrollment_id))
