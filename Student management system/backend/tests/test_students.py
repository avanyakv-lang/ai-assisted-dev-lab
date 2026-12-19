from datetime import date

from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Department, Student, User


def create_students(app, count=12, prefix="Ana"):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.flush()
        for index in range(count):
            name = prefix if index == 0 else f"Student{index}"
            user = User(
                email=f"{name.lower().replace(' ', '')}{index}@sms.test",
                password_hash=generate_password_hash("Student@123"),
                role="student",
                display_name=f"{name} Test",
                is_active=True,
            )
            student = Student(
                user=user,
                roll_number=f"CS24{index:03d}",
                first_name=name,
                last_name="Test",
                dob=date(2005, 1, 1),
                gender="female",
                department=department,
                semester=(index % 8) + 1,
                admission_year=2024,
                status="active",
            )
            db.session.add(student)
        db.session.commit()


def test_student_list_pagination(app, client, admin_token):
    create_students(app)

    response = client.get(
        "/api/v1/students?page=1&per_page=10",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert len(body["data"]) == 10
    assert body["meta"] == {
        "page": 1,
        "per_page": 10,
        "total": 12,
        "pages": 2,
    }


def test_student_search_is_case_insensitive(app, client, admin_token):
    create_students(app, count=3, prefix="Ana")

    response = client.get(
        "/api/v1/students?q=ANA",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["meta"]["total"] == 1
    assert body["data"][0]["first_name"] == "Ana"


def test_student_list_empty_search(app, client, admin_token):
    create_students(app, count=3)

    response = client.get(
        "/api/v1/students?q=not-found",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    assert response.get_json()["data"] == []
    assert response.get_json()["meta"]["total"] == 0


def test_student_list_student_forbidden(client, student_token):
    response = client.get(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {student_token}"},
    )

    assert response.status_code == 403


def create_student_payload(department_id, roll="CS24999", email="new.student@sms.test"):
    return {
        "roll_number": roll,
        "first_name": "New",
        "last_name": "Student",
        "email": email,
        "dob": "2005-03-14",
        "gender": "female",
        "phone": "9876543210",
        "address": "12 MG Road, Bengaluru",
        "department_id": department_id,
        "semester": 3,
        "admission_year": 2024,
    }


def test_create_student_success(app, client, admin_token):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.commit()
        department_id = department.id

    response = client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=create_student_payload(department_id),
    )

    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["roll_number"] == "CS24999"
    assert data["email"] == "new.student@sms.test"
    assert data["temp_password"]

    login = client.post("/api/v1/auth/login", json={
        "email": "new.student@sms.test",
        "password": data["temp_password"],
    })
    assert login.status_code == 200


def test_create_student_duplicate_roll(app, client, admin_token):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.commit()
        department_id = department.id

    payload = create_student_payload(department_id)
    first = client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    duplicate = client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={**payload, "email": "other.student@sms.test"},
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.get_json()["error"]["details"]["roll_number"] == (
        "Roll number already exists"
    )


def test_create_student_duplicate_email(app, client, admin_token):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.commit()
        department_id = department.id

    payload = create_student_payload(department_id)
    client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    duplicate = client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={**payload, "roll_number": "CS24998"},
    )

    assert duplicate.status_code == 409
    assert duplicate.get_json()["error"]["details"]["email"] == "Email already exists"


def test_create_student_invalid_fields(app, client, admin_token):
    with app.app_context():
        department = Department(code="CSE", name="Computer Science")
        db.session.add(department)
        db.session.commit()
        department_id = department.id

    payload = create_student_payload(department_id, roll="bad")
    payload["phone"] = "123"

    response = client.post(
        "/api/v1/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )

    assert response.status_code == 422
    details = response.get_json()["error"]["details"]
    assert "roll_number" in details
    assert "phone" in details


def test_student_detail(app, client, admin_token):
    create_students(app, count=1)

    with app.app_context():
        student_id = db.session.scalar(db.select(Student.id))

    response = client.get(
        f"/api/v1/students/{student_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["roll_number"] == "CS24000"
    assert data["department"]["code"] == "CSE"


def test_student_detail_not_found(client, admin_token):
    response = client.get(
        "/api/v1/students/999999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 404


def test_student_detail_slices_are_empty(app, client, admin_token):
    create_students(app, count=1)
    with app.app_context():
        student_id = db.session.scalar(db.select(Student.id))
    headers = {"Authorization": f"Bearer {admin_token}"}

    courses = client.get(f"/api/v1/students/{student_id}/courses", headers=headers)
    attendance = client.get(
        f"/api/v1/students/{student_id}/attendance-summary",
        headers=headers,
    )
    marks = client.get(f"/api/v1/students/{student_id}/marks", headers=headers)

    assert courses.status_code == 200
    assert courses.get_json()["data"] == []
    assert attendance.status_code == 200
    assert attendance.get_json()["data"] == []
    assert marks.status_code == 200
    assert marks.get_json()["data"] == []


def test_update_student_changes_email_and_keeps_roll(app, client, admin_token):
    create_students(app, count=1)
    with app.app_context():
        student_id = db.session.scalar(db.select(Student.id))
        department_id = db.session.scalar(db.select(Department.id))

    response = client.put(
        f"/api/v1/students/{student_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "first_name": "Updated",
            "last_name": "Student",
            "email": "updated@sms.test",
            "dob": "2005-03-14",
            "gender": "female",
            "phone": "9876543210",
            "address": "Updated address",
            "department_id": department_id,
            "semester": 4,
            "admission_year": 2024,
        },
    )

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["roll_number"] == "CS24000"
    assert data["email"] == "updated@sms.test"

    login = client.post("/api/v1/auth/login", json={
        "email": "updated@sms.test",
        "password": "Student@123",
    })
    assert login.status_code == 200


def test_deactivate_and_reactivate_student(app, client, admin_token):
    create_students(app, count=1)
    with app.app_context():
        student = db.session.scalar(db.select(Student))
        student_id = student.id
        email = student.user.email

    deactivate = client.delete(
        f"/api/v1/students/{student_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deactivate.status_code == 200
    assert deactivate.get_json()["data"]["status"] == "inactive"

    blocked_login = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Student@123",
    })
    assert blocked_login.status_code == 401

    reactivate = client.post(
        f"/api/v1/students/{student_id}/reactivate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert reactivate.status_code == 200
    assert reactivate.get_json()["data"]["status"] == "active"

    restored_login = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Student@123",
    })
    assert restored_login.status_code == 200
