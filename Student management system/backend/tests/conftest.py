import pytest
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Department, User


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_token(app):
    with app.app_context():
        admin = User(
            email="admin@sms.test",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            display_name="Admin",
        )
        db.session.add(admin)
        db.session.commit()
        return create_access_token(
            identity=str(admin.id),
            additional_claims={"role": "admin"},
        )


@pytest.fixture
def student_token(app):
    with app.app_context():
        student = User(
            email="student@sms.test",
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name="Test Student",
            is_active=True,
        )
        db.session.add(student)
        db.session.commit()
        return create_access_token(
            identity=str(student.id),
            additional_claims={"role": "student"},
        )
