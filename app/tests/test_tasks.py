# File: tests/test_tasks.py
def test_create_task(client):
    # Register & login user
    client.post("/auth/register", json={
        "email": "task@example.com",
        "password": "Task@123",
        "full_name": "Task User"
    })
    login_resp = client.post("/auth/login", json={
        "email": "task@example.com",
        "password": "Task@123"
    })
    token = login_resp.get_json()["access_token"]

    # Create project
    project_resp = client.post("/projects/", json={
        "name": "Task Project"
    }, headers={"Authorization": f"Bearer {token}"})
    project_id = project_resp.get_json()["id"]

    # Create task
    task_resp = client.post("/tasks/", json={
        "title": "Write unit tests",
        "description": "Add testing for tasks",
        "project_id": project_id
    }, headers={"Authorization": f"Bearer {token}"})

    assert task_resp.status_code == 201
    data = task_resp.get_json()
    assert data["title"] == "Write unit tests"
