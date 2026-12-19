from flask import Blueprint, request

from app.schemas import CourseCreateSchema, CourseUpdateSchema
from app.services import course_service
from app.utils.responses import paginated, success
from app.utils.security import role_required

course_bp = Blueprint("courses", __name__)


@course_bp.get("")
@role_required("admin")
def list_courses():
    items, page, per_page, total = course_service.list_courses(request.args)
    return paginated(items, page, per_page, total)


@course_bp.post("")
@role_required("admin")
def create_course():
    data = CourseCreateSchema().load(request.get_json())
    return success(course_service.create_course(data), 201)


@course_bp.get("/<int:course_id>")
@role_required("admin")
def course_detail(course_id):
    return success(course_service.course_detail(course_id))


@course_bp.put("/<int:course_id>")
@role_required("admin")
def update_course(course_id):
    data = CourseUpdateSchema().load(request.get_json())
    return success(course_service.update_course(course_id, data))


@course_bp.delete("/<int:course_id>")
@role_required("admin")
def delete_course(course_id):
    return success(course_service.delete_course(course_id))


@course_bp.get("/<int:course_id>/students")
@role_required("admin")
def course_students(course_id):
    return success(course_service.course_students(course_id))
