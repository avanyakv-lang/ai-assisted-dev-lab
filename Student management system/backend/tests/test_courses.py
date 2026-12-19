from app.extensions import db
from app.models import Course, Department


def create_departments(app):
    with app.app_context():
        cse = Department(code="CSE", name="Computer Science")
        ise = Department(code="ISE", name="Information Science")
        db.session.add_all([cse, ise])
        db.session.commit()
        return cse.id, ise.id


def test_course_list_search_and_filter(app, client, admin_token):
    cse_id, ise_id = create_departments(app)
    with app.app_context():
        db.session.add_all([
            Course(code="CS301", title="Data Structures", credits=4,
                   department_id=cse_id, semester=3),
            Course(code="IS201", title="Web Development", credits=3,
                   department_id=ise_id, semester=2),
        ])
        db.session.commit()

    headers = {"Authorization": f"Bearer {admin_token}"}
    search = client.get("/api/v1/courses?q=data", headers=headers)
    filtered = client.get(
        f"/api/v1/courses?department_id={ise_id}&semester=2",
        headers=headers,
    )

    assert search.status_code == 200
    assert [item["code"] for item in search.get_json()["data"]] == ["CS301"]
    assert filtered.status_code == 200
    assert [item["code"] for item in filtered.get_json()["data"]] == ["IS201"]


def test_course_create_success(app, client, admin_token):
    cse_id, _ = create_departments(app)

    response = client.post(
        "/api/v1/courses",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "code": "cs301",
            "title": "Data Structures",
            "credits": 4,
            "department_id": cse_id,
            "semester": 3,
            "description": "Arrays, lists, trees.",
        },
    )

    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["code"] == "CS301"
    assert data["enrollment_count"] == 0


def test_course_duplicate_code(app, client, admin_token):
    cse_id, _ = create_departments(app)
    payload = {
        "code": "CS301",
        "title": "Data Structures",
        "credits": 4,
        "department_id": cse_id,
        "semester": 3,
    }
    headers = {"Authorization": f"Bearer {admin_token}"}

    first = client.post("/api/v1/courses", headers=headers, json=payload)
    duplicate = client.post(
        "/api/v1/courses",
        headers=headers,
        json={**payload, "title": "Duplicate"},
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert duplicate.get_json()["error"]["details"]["code"] == (
        "Course code already exists"
    )


def test_course_update_keeps_code(app, client, admin_token):
    cse_id, ise_id = create_departments(app)
    with app.app_context():
        course = Course(
            code="CS301",
            title="Data Structures",
            credits=4,
            department_id=cse_id,
            semester=3,
        )
        db.session.add(course)
        db.session.commit()
        course_id = course.id

    response = client.put(
        f"/api/v1/courses/{course_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "code": "XX999",
            "title": "Database Systems",
            "credits": 3,
            "department_id": ise_id,
            "semester": 4,
            "description": "Updated course",
        },
    )

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["code"] == "CS301"
    assert data["title"] == "Database Systems"


def test_course_detail_not_found(client, admin_token):
    response = client.get(
        "/api/v1/courses/999999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 404
