# File: tests/test_auth.py
def test_user_registration_and_login(client):
    # Register
    register_resp = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "Test@123",
        "full_name": "Test User"
    })
    assert register_resp.status_code == 201

    # Login
    login_resp = client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "Test@123"
    })
    assert login_resp.status_code == 200
    data = login_resp.get_json()
    assert "access_token" in data
