from flask import Blueprint, request

from app.schemas import AttendanceSaveSchema
from app.services.attendance_service import get_roster, parse_attendance_query, save_attendance
from app.utils.responses import success
from app.utils.security import role_required

attendance_bp = Blueprint("attendance", __name__)


@attendance_bp.get("")
@role_required("admin")
def roster():
    course_id, attendance_date = parse_attendance_query(request.args)
    return success(get_roster(course_id, attendance_date))


@attendance_bp.put("")
@role_required("admin")
def save():
    data = AttendanceSaveSchema().load(request.get_json())
    return success(save_attendance(data))
