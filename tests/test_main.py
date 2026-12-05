from fastapi.testclient import TestClient
from app.main import app, repertoire_db
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    repertoire_db.clear()
    import app.main
    app.main.current_id = 1

def test_add_and_get_piece():
    response = client.post("/pieces", json={
        "title": "Лунная соната",
        "composer": "Людвиг ван Бетховен",
        "duration_seconds": 900,
        "genre": "Классика"
    })
    assert response.status_code == 201
    assert response.json()["id"] == 1

    get_resp = client.get("/pieces")
    assert get_resp.status_code == 200
    assert len(get_resp.json()) == 1

def test_generate_concert_program():
    client.post("/pieces", json={"title": "Пьеса 1", "composer": "Автор 1", "duration_seconds": 600, "genre": "Джаз"})
    client.post("/pieces", json={"title": "Пьеса 2", "composer": "Автор 2", "duration_seconds": 1200, "genre": "Джаз"})
    client.post("/pieces", json={"title": "Пьеса 3", "composer": "Автор 3", "duration_seconds": 1800, "genre": "Джаз"})

    # Лимит 35 минут (2100 секунд) -> должны войти Пьеса 1 (10 мин) и Пьеса 2 (20 мин)
    resp = client.post("/concerts/generate?concert_name=Вечер джаза&max_duration_minutes=35&genre=Джаз")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["pieces"]) == 2
    assert data["total_duration_minutes"] == 30.0

def test_delete_piece():
    client.post("/pieces", json={"title": "Тест", "composer": "Автор", "duration_seconds": 300, "genre": "Рок"})
    del_resp = client.delete("/pieces/1")
    assert del_resp.status_code == 204
    assert client.delete("/pieces/1").status_code == 404
