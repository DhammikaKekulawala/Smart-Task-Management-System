# File: tests/test_dashboard.py
def test_dashboard_stats(client):
    # Register & login
    client.post("/auth/register", json={
        "email": "dash@example.com",
        "password": "Dash@123",
        "full_name": "Dashboard User"
    })
    login_resp = client.post("/auth/login", json={
        "email": "dash@example.com",
        "password": "Dash@123"
    })
    token = login_resp.get_json()["access_token"]

    # Create project
    project_resp = client.post("/projects/", json={
        "name": "Dashboard Project"
    }, headers={"Authorization": f"Bearer {token}"})
    project_id = project_resp.get_json()["id"]

    # Create task
    client.post("/tasks/", json={
        "title": "Task for dashboard",
        "project_id": project_id
    }, headers={"Authorization": f"Bearer {token}"})

    # Get stats
    stats_resp = client.get("/dashboard/stats", headers={"Authorization": f"Bearer {token}"})
    assert stats_resp.status_code == 200
    data = stats_resp.get_json()
    assert "total_tasks" in data
    assert data["total_tasks"] >= 1
