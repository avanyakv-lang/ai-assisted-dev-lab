from app import create_app
from app.config import TestConfig


def test_health_returns_ok():
    client = create_app(TestConfig).test_client()

    response = client.get(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200
    assert response.get_json() == {"data": {"status": "ok"}}
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
