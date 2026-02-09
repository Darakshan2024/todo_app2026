import pytest
import os
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

# Mock environment variables for config
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["BETTER_AUTH_SECRET"] = "test-secret"
os.environ["BETTER_AUTH_URL"] = "http://localhost:3000"

from backend.src.main import app
from backend.src.database import get_session
from backend.src.api.deps import get_db_user
from backend.src.models.user import User

# Test engine with SQLite in-memory
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Shared test user
test_user = User(email="test@example.com", hashed_password="fake")

def get_test_session():
    with Session(engine) as session:
        yield session

def get_test_user_override():
    return test_user

# Overrides
app.dependency_overrides[get_session] = get_test_session
app.dependency_overrides[get_db_user] = get_test_user_override

client = TestClient(app)

@pytest.fixture(name="session", autouse=True)
def session_fixture():
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_todo():
    response = client.post("/api/todos/", json={"title": "Test Task", "completed": False})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["completed"] is False
    assert "id" in data

def test_list_todos():
    # Pre-add a todo manually to ensure the list works
    client.post("/api/todos/", json={"title": "Task 1"})
    client.post("/api/todos/", json={"title": "Task 2"})

    response = client.get("/api/todos/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"

def test_update_todo():
    # Create
    create_res = client.post("/api/todos/", json={"title": "Original"})
    todo_id = create_res.json()["id"]

    # Update
    update_res = client.put(f"/api/todos/{todo_id}", json={"title": "Updated", "completed": True})
    assert update_res.status_code == 200
    assert update_res.json()["title"] == "Updated"
    assert update_res.json()["completed"] is True

def test_delete_todo():
    # Create
    create_res = client.post("/api/todos/", json={"title": "To Delete"})
    todo_id = create_res.json()["id"]

    # Delete
    del_res = client.delete(f"/api/todos/{todo_id}")
    assert del_res.status_code == 200

    # Verify gone
    get_res = client.get("/api/todos/")
    assert all(t["id"] != todo_id for t in get_res.json())
