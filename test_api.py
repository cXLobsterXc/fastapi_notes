import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, engine
from models import Base

# Создаем тестового клиента
client = TestClient(app)

# Фикстура: перед каждым тестом пересоздаем таблицы (чистая БД)
@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

def test_register_and_login():
    # 1. Регистрация
    response = client.post("/register", json={
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    # 2. Вход
    response = client.post("/login", data={
        "username": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_create_and_get_notes():
    # Сначала регистрируемся и получаем токен
    response = client.post("/register", json={
        "email": "noteuser@example.com",
        "password": "password123"
    })
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаем заметку
    response = client.post("/notes", json={
        "title": "Тестовая заметка",
        "content": "Это тестовое содержимое"
    }, headers=headers)
    assert response.status_code == 200
    note_id = response.json()["id"]

    # Получаем список заметок
    response = client.get("/notes", headers=headers)
    assert response.status_code == 200
    notes = response.json()
    assert len(notes) == 1
    assert notes[0]["title"] == "Тестовая заметка"

    # Получаем одну заметку по ID
    response = client.get(f"/notes/{note_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["content"] == "Это тестовое содержимое"