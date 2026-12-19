from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Course, Enrollment, Mark, Student
from app.utils.errors import BadRequestError, NotFoundError, ValidationFailed
from app.utils.serializers import marks_summary


def get_marks_roster(course_id):
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")
    enrollments = db.session.scalars(
        select(Enrollment)
        .join(Enrollment.student)
        .options(
            joinedload(Enrollment.student),
            joinedload(Enrollment.course),
            selectinload(Enrollment.marks),
        )
        .where(
            Enrollment.course_id == course_id,
            Student.status == "active",
        )
        .order_by(Student.roll_number)
    ).all()
    result = []
    for enrollment in enrollments:
        summary = marks_summary(enrollment)
        result.append({
            "student_id": enrollment.student.id,
            "roll_number": enrollment.student.roll_number,
            "name": f"{enrollment.student.first_name} {enrollment.student.last_name}",
            "marks": summary["marks"],
            "percentage": summary["percentage"],
            "grade": summary["grade"],
        })
    return result


def parse_marks_query(args):
    try:
        course_id = int(args["course_id"])
    except (KeyError, TypeError, ValueError):
        raise BadRequestError("Invalid course_id", {"course_id": "Select a course"})
    return course_id


def save_marks(data):
    course_id = data["course_id"]
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")
    max_marks = data["max_marks"]
    records = data["records"]
    if any(record["obtained_marks"] > max_marks for record in records):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {
                f"records.{index}.obtained_marks":
                    f"Marks must be between 0 and {max_marks}"
                for index, record in enumerate(records)
                if record["obtained_marks"] > max_marks
            },
        )
    student_ids = [record["student_id"] for record in records]
    if len(student_ids) != len(set(student_ids)):
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"records": "Each student may appear only once"},
        )
    enrollments = db.session.scalars(
        select(Enrollment)
        .join(Enrollment.student)
        .options(selectinload(Enrollment.marks))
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
    for record in records:
        enrollment = by_student[record["student_id"]]
        mark = next(
            (item for item in enrollment.marks if item.exam_type == data["exam_type"]),
            None,
        )
        if mark is None:
            mark = Mark(enrollment_id=enrollment.id, exam_type=data["exam_type"])
            db.session.add(mark)
        mark.max_marks = max_marks
        mark.obtained_marks = Decimal(str(record["obtained_marks"]))
    db.session.commit()
    return {"saved": len(records)}


def summaries_for_student(student):
    enrollments = db.session.scalars(
        select(Enrollment)
        .options(
            joinedload(Enrollment.course),
            selectinload(Enrollment.marks),
        )
        .where(Enrollment.student_id == student.id)
    ).all()
    return [marks_summary(item) for item in enrollments]
