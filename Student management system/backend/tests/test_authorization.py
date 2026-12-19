def test_admin_dashboard_allowed(app, client, admin_token):
    response = client.get(
        "/api/v1/dashboard/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200


def test_student_dashboard_forbidden(client, student_token):
    response = client.get(
        "/api/v1/dashboard/stats",
        headers={"Authorization": f"Bearer {student_token}"},
    )

    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "FORBIDDEN"


def test_admin_student_portal_forbidden(app, client, admin_token):
    response = client.get(
        "/api/v1/me/profile",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 403
