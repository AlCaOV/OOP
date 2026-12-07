import json
import sqlite3

import pytest

from app import create_app, export_tasks

pytestmark = pytest.mark.integration


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def read_db(db_path):
    connection = sqlite3.connect(db_path)
    rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    connection.close()
    return rows


def read_json(export_path):
    return json.loads(export_path.read_text(encoding="utf-8"))


def test_create_task(resources):
    client, db_path, export_path = resources
    response = client.post("/tasks", json={"title": "Вивчити pytest"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert read_db(db_path) == [(1, "Вивчити pytest")]
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]


def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == ["Перше", "Друге"]


def test_get_empty_tasks(resources):
    client, _, _ = resources
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_two_tasks_order(resources):
    client, db_path, _ = resources
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})
    assert read_db(db_path) == [(1, "Перше"), (2, "Друге")]


@pytest.mark.parametrize("data", [{}, {"title": ""}, {"title": "   "}, {"name": "Завдання"}])
def test_create_without_title(resources, data):
    client, db_path, export_path = resources
    response = client.post("/tasks", json=data)
    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert read_db(db_path) == []
    assert not export_path.exists()


def test_export_empty_list(resources):
    _, db_path, export_path = resources
    export_tasks(db_path, export_path)
    assert read_json(export_path) == []


def test_broken_json(resources):
    client, _, export_path = resources
    export_path.write_text('[{"id": 1, "title"', encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        read_json(export_path)
    client.post("/tasks", json={"title": "Нове"})
    assert read_json(export_path) == [{"id": 1, "title": "Нове"}]


def test_delete_task(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})
    response = client.delete("/tasks/1")
    assert response.status_code == 200
    assert read_db(db_path) == [(2, "Друге")]
    assert read_json(export_path) == [{"id": 2, "title": "Друге"}]


def test_delete_unknown_task(resources):
    client, db_path, _ = resources
    client.post("/tasks", json={"title": "Перше"})
    response = client.delete("/tasks/99")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Завдання не знайдено"}
    assert read_db(db_path) == [(1, "Перше")]
