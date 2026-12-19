from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User


def test_login_success(app, client):
    with app.app_context():
        db.session.add(User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
            is_active=True,
        ))
        db.session.commit()

    response = client.post("/api/v1/auth/login", json={
        "email": "admin@sms.test",
        "password": "Admin@123",
    })

    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["access_token"]
    assert data["user"] == {
        "id": 1,
        "email": "admin@sms.test",
        "role": "admin",
        "name": "Admin",
    }


def test_login_wrong_password_returns_same_401(app, client):
    with app.app_context():
        db.session.add(User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
            is_active=True,
        ))
        db.session.commit()

    response = client.post("/api/v1/auth/login", json={
        "email": "admin@sms.test",
        "password": "Wrong@123",
    })

    assert response.status_code == 401
    assert response.get_json()["error"]["message"] == "Invalid email or password"


def test_login_inactive_user_returns_same_401(app, client):
    with app.app_context():
        db.session.add(User(
            email="inactive@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name="Inactive",
            is_active=False,
        ))
        db.session.commit()

    response = client.post("/api/v1/auth/login", json={
        "email": "inactive@sms.test",
        "password": "Student@123",
    })

    assert response.status_code == 401
    assert response.get_json()["error"]["message"] == "Invalid email or password"


def test_login_missing_field_returns_422(client):
    response = client.post("/api/v1/auth/login", json={"email": "admin@sms.test"})

    assert response.status_code == 422
    assert "password" in response.get_json()["error"]["details"]


def test_me_requires_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "UNAUTHENTICATED"


def test_change_password_success(app, client, admin_token):
    response = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"current_password": "Admin@123", "new_password": "NewPass123"},
    )

    assert response.status_code == 200
    assert response.get_json()["data"] == {"message": "Password updated"}


def test_change_password_wrong_current(app, client, admin_token):
    response = client.post(
        "/api/v1/auth/change-password",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"current_password": "Wrong@123", "new_password": "NewPass123"},
    )

    assert response.status_code == 422
    assert response.get_json()["error"]["details"]["current_password"] == (
        "Current password is incorrect"
    )
