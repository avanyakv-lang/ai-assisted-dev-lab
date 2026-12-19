from app.extensions import db
from app.models import Department


def test_departments_requires_authentication(client):
    response = client.get("/api/v1/departments")

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "UNAUTHENTICATED"


def test_departments_returns_seeded_list(app, client, admin_token):
    with app.app_context():
        db.session.add_all([
            Department(code="CSE", name="Computer Science and Engineering"),
            Department(code="ISE", name="Information Science and Engineering"),
        ])
        db.session.commit()

    response = client.get(
        "/api/v1/departments",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "data": [
            {"id": 1, "code": "CSE", "name": "Computer Science and Engineering"},
            {"id": 2, "code": "ISE", "name": "Information Science and Engineering"},
        ]
    }
