# File: tests/test_projects.py
from flask_jwt_extended import create_access_token

def test_create_project(client):
    # Register and login user
    client.post("/auth/register", json={
        "email": "proj@example.com",
        "password": "Proj@123",
        "full_name": "Project User"
    })
    login_resp = client.post("/auth/login", json={
        "email": "proj@example.com",
        "password": "Proj@123"
    })
    token = login_resp.get_json()["access_token"]

    # Create project
    resp = client.post("/projects/", json={
        "name": "Test Project",
        "description": "Testing project creation"
    }, headers={"Authorization": f"Bearer {token}"})

    assert resp.status_code == 201
    data = resp.get_json()
    assert data["name"] == "Test Project"
