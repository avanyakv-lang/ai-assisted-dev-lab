from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Course, Department, Enrollment, Student
from app.utils.errors import ConflictError, NotFoundError, ValidationFailed
from app.utils.pagination import pagination_args
from app.utils.serializers import course_data


def list_courses(args):
    page, per_page = pagination_args(args)
    query = select(Course).options(
        joinedload(Course.department),
        selectinload(Course.enrollments),
    )
    if args.get("q"):
        pattern = f"%{args['q'].strip()}%"
        query = query.where(
            Course.code.ilike(pattern) | Course.title.ilike(pattern)
        )
    if args.get("department_id"):
        try:
            department_id = int(args["department_id"])
        except ValueError:
            from app.utils.errors import BadRequestError

            raise BadRequestError(
                "Invalid department",
                {"department_id": "Department id must be an integer"},
            )
        if department_id < 1:
            from app.utils.errors import BadRequestError

            raise BadRequestError(
                "Invalid department",
                {"department_id": "Department id must be positive"},
            )
        query = query.where(Course.department_id == department_id)
    if args.get("semester"):
        try:
            semester = int(args["semester"])
        except ValueError:
            from app.utils.errors import BadRequestError

            raise BadRequestError(
                "Invalid semester",
                {"semester": "Semester must be an integer"},
            )
        if not 1 <= semester <= 8:
            from app.utils.errors import BadRequestError

            raise BadRequestError(
                "Invalid semester",
                {"semester": "Semester must be between 1 and 8"},
            )
        query = query.where(Course.semester == semester)
    total = db.session.scalar(
        select(func.count()).select_from(query.order_by(None).subquery())
    ) or 0
    courses = db.session.scalars(
        query.order_by(Course.code).limit(per_page).offset((page - 1) * per_page)
    ).unique().all()
    return [course_data(course, include_count=True) for course in courses], page, per_page, total


def get_course(course_id):
    course = db.session.scalar(
        select(Course)
        .options(joinedload(Course.department), selectinload(Course.enrollments))
        .where(Course.id == course_id)
    )
    if course is None:
        raise NotFoundError("Course not found")
    return course


def course_detail(course_id):
    return course_data(get_course(course_id), include_count=True)


def create_course(data):
    if db.session.scalar(select(Department.id).where(Department.id == data["department_id"])) is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"department_id": "Select a department"},
        )
    if db.session.scalar(select(Course.id).where(func.lower(Course.code) == data["code"].lower())):
        raise ConflictError("Course code already exists", {"code": "Course code already exists"})
    course = Course(**{**data, "code": data["code"].upper()})
    db.session.add(course)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if db.session.scalar(select(Course.id).where(func.lower(Course.code) == data["code"].lower())):
            raise ConflictError(
                "Course code already exists",
                {"code": "Course code already exists"},
            )
        raise
    return course_data(get_course(course.id), include_count=True)


def update_course(course_id, data):
    course = get_course(course_id)
    if db.session.get(Department, data["department_id"]) is None:
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"department_id": "Select a department"},
        )
    for key, value in data.items():
        setattr(course, key, value)
    db.session.commit()
    return course_data(get_course(course_id), include_count=True)


def delete_course(course_id):
    course = get_course(course_id)
    if course.enrollments:
        raise ConflictError("Cannot delete a course that has enrolled students")
    db.session.delete(course)
    db.session.commit()
    return {"id": course_id, "status": "deleted"}


def course_students(course_id):
    get_course(course_id)
    enrollments = db.session.scalars(
        select(Enrollment)
        .join(Enrollment.student)
        .options(joinedload(Enrollment.student))
        .where(
            Enrollment.course_id == course_id,
            Student.status == "active",
        )
        .order_by(Student.roll_number)
    ).all()
    return [
        {
            "enrollment_id": item.id,
            "student": {
                "id": item.student.id,
                "roll_number": item.student.roll_number,
                "first_name": item.student.first_name,
                "last_name": item.student.last_name,
            },
        }
        for item in enrollments
    ]


def enroll_student(student_id, course_id):
    student = db.session.get(Student, student_id)
    if student is None:
        raise NotFoundError("Student not found")
    if student.status != "active":
        raise ValidationFailed(
            "Please fix the highlighted fields",
            {"student_id": "Inactive students cannot be enrolled"},
        )
    if db.session.get(Course, course_id) is None:
        raise NotFoundError("Course not found")
    existing = db.session.scalar(
        select(Enrollment.id).where(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id,
        )
    )
    if existing is not None:
        raise ConflictError("Student is already enrolled in this course")
    enrollment = Enrollment(student_id=student_id, course_id=course_id)
    db.session.add(enrollment)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ConflictError("Student is already enrolled in this course")
    return {
        "id": enrollment.id,
        "student_id": student_id,
        "course_id": course_id,
        "enrolled_on": enrollment.enrolled_on.isoformat(),
    }


def unenroll(enrollment_id):
    enrollment = db.session.get(Enrollment, enrollment_id)
    if enrollment is None:
        raise NotFoundError("Enrollment not found")
    db.session.delete(enrollment)
    db.session.commit()
    return {"id": enrollment_id, "status": "deleted"}
