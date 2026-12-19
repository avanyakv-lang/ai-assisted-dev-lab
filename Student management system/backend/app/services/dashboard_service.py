from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Course, Department, Enrollment, Student


def dashboard_stats():
    total_students = db.session.scalar(
        select(func.count(Student.id)).where(Student.status == "active")
    ) or 0
    total_courses = db.session.scalar(select(func.count(Course.id))) or 0
    total_enrollments = db.session.scalar(select(func.count(Enrollment.id))) or 0
    total_departments = db.session.scalar(select(func.count(Department.id))) or 0
    department_rows = db.session.execute(
        select(Department.code, func.count(Student.id))
        .outerjoin(
            Student,
            (Student.department_id == Department.id) & (Student.status == "active"),
        )
        .group_by(Department.id)
        .order_by(Department.code)
    ).all()
    recent = db.session.scalars(
        select(Student)
        .options(joinedload(Student.department))
        .where(Student.status == "active")
        .order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
    ).all()
    return {
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_departments": total_departments,
        "students_by_department": [
            {"code": code, "count": count} for code, count in department_rows
        ],
        "recent_students": [
            {
                "id": item.id,
                "roll_number": item.roll_number,
                "name": f"{item.first_name} {item.last_name}",
                "department_code": item.department.code,
                "created_at": item.created_at.isoformat(),
            }
            for item in recent
        ],
    }
