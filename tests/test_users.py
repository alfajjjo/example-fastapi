from tkinter.scrolledtext import example

import pytest
from jose import jwt
from app import schemas
# from .test_database import client, session
from app.config import settings


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_create_user(client):
    response = client.post("/users", json={"email": "satou@example.com", "password": "satou"})
    new_user = schemas.UserOut(**response.json())
    assert response.status_code == 201
    assert new_user.email == "satou@example.com"

def test_login_user(client, test_user):
    response = client.post("/login", data={"username": test_user['email'], "password": test_user['password']})
    login_response = schemas.Token(**response.json())
    payload = jwt.decode(login_response.access_token, settings.secret_key, algorithms=[settings.algorithm])
    id = payload.get("user_id")
    assert id == test_user["id"]
    assert login_response.token_type == "bearer"
    assert response.status_code == 200

@pytest.mark.parametrize("email, password, status_code",  [
    ("wrongemail@test.com", "satou", 403),
    ("satou@example.com", "wrongpassword", 403),
    (None, "satou", 403),
    ("satou@example.com", None, 403)])
def test_invalid_login(client, test_user, email, password, status_code):
    response = client.post(
        "/login", data={"username": email, "password": password}
    )
    assert response.status_code == status_code
    #assert response.json().get("detail") == "Invalid Credentials"

