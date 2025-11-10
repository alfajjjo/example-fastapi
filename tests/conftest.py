import pytest
from fastapi.testclient import TestClient
from app.database import get_db, Base
from app.main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.oauth2 import create_access_token

from app.config import settings

SQLALCHEMY_DATABASE_URL = (f'postgresql://{settings.database_username}:{settings.database_password}'
                           f'@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test')

engine = create_engine(SQLALCHEMY_DATABASE_URL)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# client = TestClient(app)

@pytest.fixture()
def session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def client(session):
    def override_get_db():
        try:
            yield session
        finally:
            session.close()
    # Override the dependency for the database
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    #run our code after our test finishes


@pytest.fixture()
def test_user(client):
    user = {"email": "satou@example.com", "password": "satou"}
    response = client.post("/users", json=user)
    assert response.status_code == 201
    new_user = response.json()
    new_user["password"] = user["password"]
    return new_user

@pytest.fixture()
def test_user_2(client):
    user = {"email": "alpha@example.com", "password": "alpha"}
    response = client.post("/users", json=user)
    assert response.status_code == 201
    new_user = response.json()
    new_user["password"] = user["password"]
    return new_user


@pytest.fixture()
def test_token(test_user):
    return create_access_token({"user_id": test_user["id"]})

@pytest.fixture()
def authorized_client(client, test_token):
    client.headers = {
        **client.headers,
        "Authorization": f"Bearer {test_token}"
    }
    return client

@pytest.fixture()
def test_posts(test_user, session, test_user_2):
    posts_data = [{"title": "post 1", "content": "1st content", "owner_id": test_user["id"]},
             {"title": "post 2", "content": "2nd content", "owner_id": test_user["id"]},
             {"title": "post 3", "content": "3rd content", "owner_id": test_user["id"]},
             {"title": "post 4", "content": "4th content", "owner_id": test_user_2["id"]}]

    def create_post_model(post):
        return models.Post(**post)

    post_map = map(create_post_model, posts_data)
    posts = list(post_map)

    session.add_all(posts)
    session.commit()
    posts = session.query(models.Post).all()
    return posts

