from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Attendance, Course, Enrollment, Student
from app.utils.errors import BadRequestError, NotFoundError, ValidationFailed
from app.utils.serializers import attendance_summary


def get_roster(course_id, attendance_date):
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found")
    enrollments = db.session.scalars(
        select(Enrollment)
        .join(Enrollment.student)
        .options(
            joinedload(Enrollment.student),
            selectinload(Enrollment.attendance),
        )
        .where(
            Enrollment.course_id == course_id,
            Student.status == "active",
        )
        .order_by(Student.roll_number)
    ).all()
    result = []
    for enrollment in enrollments:
        saved = next(
            (row for row in enrollment.attendance if row.date == attendance_date),
            None,
        )
        result.append({
            "student_id": enrollment.student.id,
            "roll_number": enrollment.student.roll_number,
            "name": f"{enrollment.student.first_name} {enrollment.student.last_name}",
            "status": saved.status if saved else None,
        })
    return result


def parse_attendance_query(args):
    try:
        course_id = int(args["course_id"])
    except (KeyError, TypeError, ValueError):
        raise BadRequestError("Invalid course_id", {"course_id": "Select a course"})
    try:
        attendance_date = date.fromisoformat(args["date"])
    except (KeyError, TypeError, ValueError):
        raise BadRequestError("Invalid date", {"date": "Date must use YYYY-MM-DD"})
    return course_id, attendance_date


def save_attendance(data):
    course_id = data["course_id"]
    attendance_date = data["date"]
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")
    student_ids = [record["student_id"] for record in data["records"]]
    if len(student_ids) != len(set(student_ids)):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"records": "Each student may appear only once"},
        )
    enrollments = db.session.scalars(
        select(Enrollment)
        .join(Enrollment.student)
        .options(selectinload(Enrollment.attendance))
        .where(
            Enrollment.course_id == course_id,
            Student.status == "active",
            Student.id.in_(student_ids),
        )
    ).all() if student_ids else []
    by_student = {item.student_id: item for item in enrollments}
    if set(by_student) != set(student_ids):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"records": "Students must be actively enrolled in this course"},
        )
    try:
        for record in data["records"]:
            enrollment = by_student[record["student_id"]]
            row = next(
                (item for item in enrollment.attendance if item.date == attendance_date),
                None,
            )
            if row is None:
                row = Attendance(enrollment_id=enrollment.id, date=attendance_date)
                db.session.add(row)
            row.status = record["status"]
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return {"saved": len(data["records"])}


def summaries_for_student(student):
    enrollments = db.session.scalars(
        select(Enrollment)
        .options(
            joinedload(Enrollment.course),
            selectinload(Enrollment.attendance),
        )
        .where(Enrollment.student_id == student.id)
    ).all()
    return [attendance_summary(item) for item in enrollments]
