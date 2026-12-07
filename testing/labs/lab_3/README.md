# Звіт до роботи
## Тема: _Покриття коду (Coverage)_
### Мета роботи: _Навчитись вимірювати покриття коду тестами, читати звіт coverage та розуміти, що він показує, а що ні._

---
### Виконання роботи
Файли роботи:
- [app.py](app.py) — клас `Figure` з прикладу + точка входу;
- [test_app.py](test_app.py) — тести pytest;
- [test_unittest.py](test_unittest.py) — тести unittest;
- [test_quality.py](test_quality.py) — тест без перевірки і з перевіркою;
- [.coveragerc](.coveragerc) — налаштування coverage;
- [tests.yml](../../../.github/workflows/tests.yml) — перевірка покриття в CI.

#### 1. Встановлення і запуск
```bash
cd testing
poetry add --group dev coverage pytest pytest-cov
cd labs/lab_3
poetry run coverage erase
poetry run coverage run -m pytest test_app.py
poetry run coverage report -m
```

#### 2. Покриття до і після додавання тестів
Спочатку був один тест тільки для трикутника:
```text
1 passed in 0.01s
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      16      3      6      3    73%   13, 16, 20
----------------------------------------------------
TOTAL       16      3      6      3    73%
```
Пропущені рядки:
- 13 — `return 4`, бо не було тестів для квадрата і прямокутника;
- 16 — `return 0`, бо не було тесту для невідомого типу;
- 20 — `print` у точці входу, бо тести імпортують файл, а не запускають його.

Додав тести для квадрата, прямокутника, невідомого типу і неправильних даних:
```text
6 passed in 0.02s
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      16      1      6      1    91%   20
----------------------------------------------------
TOTAL       16      1      6      1    91%
```
Покриття виросло з 73% до 91%, залишився лише рядок 20.

Параметр `source = .` охоплює `app.py`, а тестових файлів у звіті немає через `omit = test_*.py`.

#### 3. pragma: no cover
Позначив точку входу:
```python
if __name__ == "__main__":  # pragma: no cover
    print(Figure("квадрат", 5).get_angles)
```
```text
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      14      0      4      0   100%
----------------------------------------------------
TOTAL       14      0      4      0   100%
```
Було 91%, стало 100%. Це коректне виключення, бо тут тільки виведення прикладу на екран при ручному запуску. Вся логіка (`__init__` і `get_angles`) далі вимірюється.

#### 4. Окремі запуски unittest і pytest
pytest:
```text
> poetry run coverage run -m pytest -v test_app.py
test_app.py::test_angles[квадрат-4] PASSED [ 16%]
test_app.py::test_angles[прямокутник-4] PASSED [ 33%]
test_app.py::test_angles[трикутник-3] PASSED [ 50%]
test_app.py::test_unknown_type PASSED                                    [ 66%]
test_app.py::test_invalid_length PASSED                                  [ 83%]
test_app.py::test_invalid_type PASSED                                    [100%]

> poetry run coverage report -m
app.py      14      0      4      0   100%
```
unittest:
```text
> poetry run coverage run -m unittest -v test_unittest.py
test_rectangle (test_unittest.TestFigure.test_rectangle) ... ok
test_square (test_unittest.TestFigure.test_square) ... ok
test_triangle (test_unittest.TestFigure.test_triangle) ... ok

> poetry run coverage report -m
app.py      14      1      4      1    89%   16
```
В unittest немає тесту для невідомого типу, тому рядок 16 не покритий. Перед кожним запуском робив `coverage erase`, щоб результати не змішувались.

#### 5. Покриття рядків і розгалужень
- **Покриття рядків** показує, чи виконався рядок хоча б один раз.
- **Покриття розгалужень** показує, чи пройшли тести обидва напрямки кожного `if` (і `True`, і `False`).

Наприклад, якщо є `if` без `else` і тест, де умова завжди `True`, то всі рядки будуть виконані (100%), але варіант `False` не перевірено. Це покаже тільки покриття розгалужень (`BrPart`).

#### 6. HTML та XML звіти
```bash
poetry run coverage html
poetry run coverage xml
```
- **HTML** (`htmlcov/index.html`) — для людини: у браузері видно, які рядки виконались;
- **XML** (`coverage.xml`) — для програм: CI та сервісів аналізу покриття.

![HTML-звіт](html_report.png)

Самі звіти додав у `.gitignore`.

#### 7. Мінімальний поріг
Встановив поріг 90%. З одним тестом він не проходив:
```text
FAIL Required test coverage of 90% not reached. Total coverage: 72.73%
```
З усіма тестами:
```text
> poetry run pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=90
app.py      14      0      4      0   100%
Required test coverage of 90% reached. Total coverage: 100.00%
============================= 11 passed in 0.21s ==============================
```
Цю ж команду додав у GitHub Actions (завдання `Check coverage`). Якщо покриття буде менше 90%, команда завершиться з помилкою і завдання буде червоним. Файл `coverage.xml` зберігається як артефакт.

#### 8. Чого coverage не доводить
Написав тест без перевірки і з перевіркою:
```python
def test_without_check():
    Figure("трикутник", 1).get_angles


def test_with_check():
    assert Figure("трикутник", 1).get_angles == 3
```
Потім навмисно зламав програму — замінив `return 3` на `return 33`:

| Тест | Результат | Покриття |
| :--- | :--- | :--- |
| `test_without_check` | passed | 78% |
| `test_with_check` | failed: `assert 33 == 3` | 78% |

Покриття однакове, але помилку знайшов тільки тест з `assert`. Тому 100% покриття не означає, що помилок немає: рядок міг виконатись, а його результат ніхто не перевірив.

---
### Висновок:
- **Що зроблено:** виміряв покриття, підняв його з 73% до 100%, налаштував поріг 90% локально і в CI, зробив HTML та XML звіти.
- **Чи досягнуто мети:** так.
- **Нові знання:** як читати звіт coverage, різниця між покриттям рядків і розгалужень, навіщо `pragma: no cover` і `--cov-fail-under`.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, усі завдання з :star: і :fire:.
- **Складності:** немає.
- **Feedback:** корисно, що видно конкретні рядки, які не перевірено.
- **Suggestions:** немає.
