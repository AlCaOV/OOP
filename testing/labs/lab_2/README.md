# Звіт до роботи
## Тема: _Тестування з бібліотекою pytest_
### Мета роботи: _Навчитись писати тести з бібліотекою `pytest`, використовувати параметризацію, fixtures та маркери._

---
### Виконання роботи
Файли роботи:
- [app.py](app.py) — клас `Figure` з попередньої роботи;
- [conftest.py](conftest.py) — спільні fixtures;
- [test_app.py](test_app.py) — тести;
- [pyproject.toml](../../pyproject.toml) — залежності та маркери.

#### 1. Встановлення
```bash
cd testing
poetry add --group dev pytest
```

#### 2. Параметризація
Один тест виконується для всіх дозволених фігур:
```python
@pytest.mark.parametrize("figure_type", Figure.FIGURES)
def test_allowed_figure(figure_type):
    assert Figure(figure_type, 1).get_figure_type == figure_type
```
Так само перевірив неправильні типи фігур і неправильну довжину:
```python
@pytest.mark.parametrize("figure_type", ["коло", "ромб", "", "Квадрат", "square", None, 5])
def test_invalid_type(figure_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(figure_type, 1)


@pytest.mark.parametrize("length", [0, -1, -100, -0.5])
def test_invalid_length(length):
    with pytest.raises(AssertionError, match="Довжина має бути більшою за 0!"):
        Figure("квадрат", length)
```
Якщо довжина взагалі не число (`"5"`, `None`, `[1]`), то порівняння `length > 0` дає не `AssertionError`, а `TypeError`, тому для цього окремий тест `test_invalid_length_type`.

#### 3. Fixtures
Fixture `square` повертає квадрат з довжиною 10 і залежить від іншої fixture `length`:
```python
@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    return Figure("квадрат", length)
```
Її використовують тести `test_square_type`, `test_square_length` і `test_square_angles`.

Fixture зі `scope="module"` використовується у двох тестах, але створюється один раз. Це видно з `--setup-show`:
```text
> poetry run pytest -k test_figures --setup-show -q
    SETUP    M allowed_figures
        labs/lab_2/test_app.py::test_figures_count (fixtures used: allowed_figures) .
        labs/lab_2/test_app.py::test_figures_have_square (fixtures used: allowed_figures) .
    TEARDOWN M allowed_figures
2 passed, 25 deselected in 0.02s
```

#### 4. Маркери
Маркер `unit` додав до двох тестів і запустив лише їх:
```text
> poetry run pytest -m unit -v
collecting ... collected 27 items / 25 deselected / 2 selected

test_app.py::test_triangle_type PASSED                                   [ 50%]
test_app.py::test_triangle_length PASSED                                 [100%]

====================== 2 passed, 25 deselected in 0.05s =======================
```

#### 5. Навмисно зламаний тест
У `test_square_length` замінив 10 на 11:
```text
> poetry run pytest -x --tb=short
collected 27 items

test_app.py .........F

================================== FAILURES ===================================
_____________________________ test_square_length ______________________________
test_app.py:31: in test_square_length
    assert square.get_figure_length == 11
E   assert 10 == 11
E    +  where 10 = <app.Figure object at 0x00000223349BEC50>.get_figure_length
=========================== short test summary info ===========================
FAILED test_app.py::test_square_length - assert 10 == 11
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 9 passed in 0.21s =========================
```
Перші 9 тестів пройшли, десятий впав. Через `-x` pytest зупинився і решту 17 тестів не запускав. `--tb=short` показав тільки рядок з помилкою: очікувалось 11, а насправді 10. Після цього повернув 10.

#### 6. Результат запуску
```text
> poetry run pytest -v
collecting ... collected 27 items

test_app.py::test_triangle_type PASSED                                   [  3%]
test_app.py::test_triangle_length PASSED                                 [  7%]
test_app.py::test_allowed_figure[квадрат] PASSED [ 11%]
test_app.py::test_allowed_figure[прямокутник] PASSED [ 14%]
test_app.py::test_allowed_figure[трикутник] PASSED [ 18%]
test_app.py::test_angles[квадрат-4] PASSED [ 22%]
test_app.py::test_angles[прямокутник-4] PASSED [ 25%]
test_app.py::test_angles[трикутник-3] PASSED [ 29%]
test_app.py::test_square_type PASSED                                     [ 33%]
test_app.py::test_square_length PASSED                                   [ 37%]
test_app.py::test_square_angles PASSED                                   [ 40%]
test_app.py::test_invalid_type[коло] PASSED          [ 44%]
test_app.py::test_invalid_type[ромб] PASSED          [ 48%]
test_app.py::test_invalid_type[] PASSED                                  [ 51%]
test_app.py::test_invalid_type[Квадрат] PASSED [ 55%]
test_app.py::test_invalid_type[square] PASSED                            [ 59%]
test_app.py::test_invalid_type[None] PASSED                              [ 62%]
test_app.py::test_invalid_type[5] PASSED                                 [ 66%]
test_app.py::test_invalid_length[0] PASSED                               [ 70%]
test_app.py::test_invalid_length[-1] PASSED                              [ 74%]
test_app.py::test_invalid_length[-100] PASSED                            [ 77%]
test_app.py::test_invalid_length[-0.5] PASSED                            [ 81%]
test_app.py::test_invalid_length_type[5] PASSED                          [ 85%]
test_app.py::test_invalid_length_type[None] PASSED                       [ 88%]
test_app.py::test_invalid_length_type[length2] PASSED                    [ 92%]
test_app.py::test_figures_count PASSED                                   [ 96%]
test_app.py::test_figures_have_square PASSED                             [100%]

============================= 27 passed in 0.07s ==============================
```
Українські літери в назвах параметрів pytest показує у вигляді кодів `\u...`.

#### 7. Різниця між unittest і pytest
| `unittest.TestCase` | `pytest` |
| :--- | :--- |
| тести — методи класу | тести — звичайні функції `test_...` |
| `self.assertEqual(a, b)` | `assert a == b` |
| `with self.assertRaises(...)` | `with pytest.raises(...)` |
| `setUp` / `tearDown` | fixtures |
| `subTest` у циклі — це один тест | `parametrize` — кожен набір даних є окремим тестом |
| вбудований у Python | потрібно встановити |

---
### Висновок:
- **Що зроблено:** написав 27 тестів для класу `Figure` з параметризацією, fixtures (звичайні та `scope="module"`) і маркером `unit`. Усі проходять.
- **Чи досягнуто мети:** так.
- **Нові знання:** як працюють `parametrize`, fixtures, `conftest.py`, маркери та параметри запуску `-x`, `--tb=short`, `-m`.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, усі завдання з :star: і :fire:.
- **Складності:** немає.
- **Feedback:** у pytest тести коротші, ніж в unittest.
- **Suggestions:** немає.
