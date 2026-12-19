from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload, selectinload
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Course, Department, Enrollment, Student, User
from app.utils.errors import (
    BadRequestError,
    ConflictError,
    NotFoundError,
    ValidationFailed,
)
from app.utils.pagination import pagination_args
from app.utils.security import generate_temporary_password
from app.utils.serializers import (
    attendance_summary,
    course_data,
    marks_summary,
    student_data,
)


def list_departments():
    departments = db.session.scalars(select(Department).order_by(Department.name)).all()
    return [{"id": item.id, "code": item.code, "name": item.name} for item in departments]


def list_students(args):
    page, per_page = pagination_args(args)
    query = select(Student).options(
        joinedload(Student.user),
        joinedload(Student.department),
    )
    if args.get("q"):
        pattern = f"%{args['q'].strip()}%"
        query = query.join(Student.user).where(or_(
            Student.first_name.ilike(pattern),
            Student.last_name.ilike(pattern),
            Student.roll_number.ilike(pattern),
            User.email.ilike(pattern),
        ))
    if args.get("department_id"):
        query = query.where(Student.department_id == _query_integer(args, "department_id"))
    if args.get("semester"):
        semester = _query_integer(args, "semester")
        if not 1 <= semester <= 8:
            raise BadRequestError(
                "Invalid semester",
                {"semester": "Semester must be between 1 and 8"},
            )
        query = query.where(Student.semester == semester)
    if args.get("status"):
        status = args["status"]
        if status not in ("active", "inactive"):
            raise BadRequestError("Invalid status", {"status": "Status must be active or inactive"})
        query = query.where(Student.status == status)
    query = _apply_student_sort(query, args.get("sort", "name"))
    total_query = select(func.count()).select_from(query.order_by(None).subquery())
    total = db.session.scalar(total_query) or 0
    students = db.session.scalars(
        query.limit(per_page).offset((page - 1) * per_page)
    ).unique().all()
    return [student_data(student) for student in students], page, per_page, total


def _query_integer(args, key):
    try:
        value = int(args[key])
    except (TypeError, ValueError):
        raise BadRequestError(f"Invalid {key}", {key: f"{key} must be an integer"})
    if value < 1:
        raise BadRequestError(f"Invalid {key}", {key: f"{key} must be positive"})
    return value


def _apply_student_sort(query, sort):
    descending = sort.startswith("-")
    key = sort[1:] if descending else sort
    columns = {
        "name": (Student.first_name, Student.last_name),
        "roll_number": (Student.roll_number,),
        "semester": (Student.semester,),
    }
    if key not in columns:
        raise BadRequestError("Invalid sort", {"sort": "Sort must be name, roll_number, or semester"})
    order = [column.desc() if descending else column.asc() for column in columns[key]]
    return query.order_by(*order)


def get_student(student_id):
    student = db.session.scalar(
        select(Student)
        .options(joinedload(Student.user), joinedload(Student.department))
        .where(Student.id == student_id)
    )
    if student is None:
        raise NotFoundError("Student not found")
    return student


def get_student_data(student_id):
    return student_data(get_student(student_id))


def student_data_by_id(student_id):
    return get_student_data(student_id)


def create_student(data):
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed("Please fix the highlighted fields", {
            "department_id": "Select a department",
        })
    email = data["email"].strip().lower()
    if db.session.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise _duplicate_error("email")
    if db.session.scalar(select(Student.id).where(Student.roll_number == data["roll_number"])):
        raise _duplicate_error("roll_number")
    temp_password = generate_temporary_password()
    user = User(
        email=email,
        password_hash=generate_password_hash(temp_password),
        role="student",
        display_name=f"{data['first_name']} {data['last_name']}",
        is_active=True,
    )
    student = Student(**{key: value for key, value in data.items() if key != "email"})
    student.user = user
    try:
        db.session.add(student)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if db.session.scalar(select(User.id).where(func.lower(User.email) == email)):
            raise _duplicate_error("email")
        if db.session.scalar(select(Student.id).where(Student.roll_number == data["roll_number"])):
            raise _duplicate_error("roll_number")
        raise
    return student_data(get_student(student.id)), temp_password


def _duplicate_error(field):
    label = "Email" if field == "email" else "Roll number"
    return ConflictError(
        f"{label} already exists",
        {field: f"{label} already exists"},
    )


def update_student(student_id, data):
    student = get_student(student_id)
    department = db.session.get(Department, data["department_id"])
    if department is None:
        raise ValidationFailed("Please fix the highlighted fields", {
            "department_id": "Select a department",
        })
    email = data["email"].strip().lower()
    duplicate = db.session.scalar(
        select(User.id).where(
            func.lower(User.email) == email,
            User.id != student.user_id,
        )
    )
    if duplicate:
        raise _duplicate_error("email")
    for key, value in data.items():
        if key != "email":
            setattr(student, key, value)
    student.user.email = email
    student.user.display_name = f"{data['first_name']} {data['last_name']}"
    student.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return student_data(get_student(student_id))


def set_student_status(student_id, active):
    student = get_student(student_id)
    student.status = "active" if active else "inactive"
    student.user.is_active = active
    student.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return {"id": student.id, "status": student.status}


def student_courses(student):
    enrollments = db.session.scalars(
        select(Enrollment)
        .options(joinedload(Enrollment.course).joinedload(Course.department))
        .where(Enrollment.student_id == student.id)
        .order_by(Enrollment.id)
    ).all()
    return [
        {"enrollment_id": item.id, "course": course_data(item.course, include_count=True)}
        for item in enrollments
    ]


def student_courses_by_id(student_id):
    return student_courses(get_student(student_id))


def student_attendance(student):
    enrollments = db.session.scalars(
        select(Enrollment)
        .options(
            joinedload(Enrollment.course).joinedload(Course.department),
            selectinload(Enrollment.attendance),
        )
        .where(Enrollment.student_id == student.id)
    ).all()
    return [attendance_summary(item) for item in enrollments]


def student_attendance_by_id(student_id):
    return student_attendance(get_student(student_id))


def student_marks(student):
    enrollments = db.session.scalars(
        select(Enrollment)
        .options(
            joinedload(Enrollment.course).joinedload(Course.department),
            selectinload(Enrollment.marks),
        )
        .where(Enrollment.student_id == student.id)
    ).all()
    return [marks_summary(item) for item in enrollments]


def student_marks_by_id(student_id):
    return student_marks(get_student(student_id))
