from datetime import date
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Course, Department, Enrollment, Student, User


def test_dashboard_counts_active_students(app, client, admin_token):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.flush()

        active_user = User(
            email="active@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name="Active Student",
        )
        inactive_user = User(
            email="inactive@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name="Inactive Student",
            is_active=False,
        )
        db.session.add_all([active_user, inactive_user])
        db.session.flush()

        active = Student(
            user=active_user,
            roll_number="CS24001",
            first_name="Active",
            last_name="Student",
            dob=date(2005, 1, 1),
            gender="female",
            department=department,
            semester=1,
            admission_year=2024,
            status="active",
        )
        inactive = Student(
            user=inactive_user,
            roll_number="CS24002",
            first_name="Inactive",
            last_name="Student",
            dob=date(2005, 1, 2),
            gender="male",
            department=department,
            semester=1,
            admission_year=2024,
            status="inactive",
        )
        db.session.add_all([active, inactive])
        db.session.flush()

        course_one = Course(
            code="CS301",
            title="Data Structures",
            credits=4,
            semester=3,
            department=department,
        )
        course_two = Course(
            code="CS302",
            title="Database Systems",
            credits=4,
            semester=3,
            department=department,
        )
        db.session.add_all([course_one, course_two])
        db.session.flush()
        db.session.add(Enrollment(student=active, course=course_one))
        db.session.commit()

    response = client.get(
        "/api/v1/dashboard/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["total_students"] == 1
    assert data["total_courses"] == 2
    assert data["total_enrollments"] == 1
    assert data["total_departments"] == 1
    assert data["students_by_department"] == [{"code": "CSE", "count": 1}]
