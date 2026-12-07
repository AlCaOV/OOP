# Звіт до роботи
## Тема: _Інтеграційне тестування: вебзастосунки, файли та бази даних_
### Мета роботи: _Навчитись писати інтеграційні тести, які перевіряють спільну роботу Flask-застосунку, бази даних SQLite та JSON-файла._

---
### Виконання роботи
Файли роботи:
- [app.py](app.py) — Flask-застосунок з прикладу + маршрут `DELETE`;
- [test_app.py](test_app.py) — інтеграційні тести.

#### 1. Встановлення і запуск
```bash
cd testing
poetry add flask
poetry add --group dev pytest
cd labs/lab_4
poetry run pytest -v
poetry run pytest test_app.py::test_create_task -v
```

#### 2. Підготовка тестів
Для кожного тесту створюється своя тимчасова база і JSON-файл у папці `tmp_path`, тому тести не залежать один від одного:
```python
@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path
```

#### 3. Перевірка HTTP, SQLite та JSON
Тест створення завдання перевіряє все разом — відповідь, запис у базі та файл:
```python
def test_create_task(resources):
    client, db_path, export_path = resources
    response = client.post("/tasks", json={"title": "Вивчити pytest"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert read_db(db_path) == [(1, "Вивчити pytest")]
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]
```
Функції `read_db` і `read_json` читають базу і файл напряму, без Flask.

Запит без `title` (також з порожнім значенням і з пробілами) має повернути 400 і нічого не зберегти:
```python
@pytest.mark.parametrize("data", [{}, {"title": ""}, {"title": "   "}, {"name": "Завдання"}])
def test_create_without_title(resources, data):
    client, db_path, export_path = resources
    response = client.post("/tasks", json=data)
    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert read_db(db_path) == []
    assert not export_path.exists()
```

#### 4. Порожній список і пошкоджений JSON
- `test_export_empty_list` — якщо завдань немає, у файл записується `[]`;
- `test_broken_json` — пошкоджений файл не читається (`JSONDecodeError`), але після створення нового завдання застосунок перезаписує його правильними даними.

#### 5. Маршрут DELETE
Спочатку написав тести, а маршруту ще не було, тому два тести впали:
```text
> poetry run pytest -q --tb=short
..........FF                                                             [100%]
================================== FAILURES ===================================
______________________________ test_delete_task _______________________________
test_app.py:92: in test_delete_task
    assert response.status_code == 200
E   assert 404 == 200
...
FAILED test_app.py::test_delete_task - assert 404 == 200
FAILED test_app.py::test_delete_unknown_task - AssertionError: assert None ==...
2 failed, 10 passed in 2.63s
```
Після цього додав маршрут:
```python
@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "Завдання не знайдено"}), 404
    export_tasks(db_path, export_path)
    return jsonify({"id": task_id})
```
Тест перевіряє, що запис зник і з бази, і з JSON-файла:
```python
response = client.delete("/tasks/1")
assert response.status_code == 200
assert read_db(db_path) == [(2, "Друге")]
assert read_json(export_path) == [{"id": 2, "title": "Друге"}]
```

#### 6. Які компоненти взаємодіють у тестах
| Тест | Flask | SQLite | JSON-файл |
| :--- | :---: | :---: | :---: |
| `test_create_task` | + | + | + |
| `test_get_tasks` | + | + | + |
| `test_get_empty_tasks` | + | + | |
| `test_two_tasks_order` | + | + | + |
| `test_create_without_title` | + | + | + |
| `test_export_empty_list` | | + | + |
| `test_broken_json` | + | + | + |
| `test_delete_task` | + | + | + |
| `test_delete_unknown_task` | + | + | + |

#### 7. Результат
```text
> poetry run pytest -v
collecting ... collected 12 items

test_app.py::test_create_task PASSED                                     [  8%]
test_app.py::test_get_tasks PASSED                                       [ 16%]
test_app.py::test_get_empty_tasks PASSED                                 [ 25%]
test_app.py::test_two_tasks_order PASSED                                 [ 33%]
test_app.py::test_create_without_title[data0] PASSED                     [ 41%]
test_app.py::test_create_without_title[data1] PASSED                     [ 50%]
test_app.py::test_create_without_title[data2] PASSED                     [ 58%]
test_app.py::test_create_without_title[data3] PASSED                     [ 66%]
test_app.py::test_export_empty_list PASSED                               [ 75%]
test_app.py::test_broken_json PASSED                                     [ 83%]
test_app.py::test_delete_task PASSED                                     [ 91%]
test_app.py::test_delete_unknown_task PASSED                             [100%]

============================= 12 passed in 0.51s ==============================
```

---
### Висновок:
- **Що зроблено:** написав 12 інтеграційних тестів для Flask-застосунку і додав маршрут видалення завдання. Усі тести проходять.
- **Чи досягнуто мети:** так.
- **Нові знання:** тестовий клієнт Flask, fixture `tmp_path`, перевірка бази і файлів у тестах, різниця між юніт-тестом та інтеграційним тестом.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, усі завдання з :star: і :fire:.
- **Складності:** немає.
- **Feedback:** зручно, що не треба запускати справжній сервер.
- **Suggestions:** немає.
