# Звіт до роботи
## Тема: _Автоматизація запуску тестів через GitHub Actions_
### Мета роботи: _Навчитись створювати Workflow у GitHub Actions, автоматично запускати тести, використовувати тригери, умови та баджі._

[![Python tests](https://github.com/AlCaOV/OOP/actions/workflows/tests.yml/badge.svg)](https://github.com/AlCaOV/OOP/actions/workflows/tests.yml)
[![Manual workflow](https://github.com/AlCaOV/OOP/actions/workflows/manual.yml/badge.svg)](https://github.com/AlCaOV/OOP/actions/workflows/manual.yml)

---
### Виконання роботи
Файли роботи:
- [tests.yml](../../../.github/workflows/tests.yml) — запуск тестів;
- [manual.yml](../../../.github/workflows/manual.yml) — ручний запуск з параметром.

#### 1. Workflow з тестами
Workflow `Python tests` завантажує код, встановлює Python і залежності через Poetry, запускає програму з першої роботи і тести з усіх робіт:
```yml
- name: Run Python
  run: python testing/labs/lab_1/app.py
- name: Lab 1 unittest
  working-directory: testing/labs/lab_1
  run: poetry run python -m unittest -v
- name: Lab 2 pytest
  working-directory: testing/labs/lab_2
  run: poetry run pytest -v
```

#### 2. Тригери
`Python tests` запускається при push та pull request у `main`, а також за розкладом — щосереди о 15:30 (UTC):
```yml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    - cron: "30 15 * * 3"
```
`Manual workflow` запускається вручну і приймає параметр `name`:
```yml
on:
  workflow_dispatch:
    inputs:
      name:
        description: "Ім'я"
        default: "Executer"
        required: true
```

#### 3. Декілька Workflow
У вкладці `Actions` видно обидва Workflow (`pages-build-deployment` створив сам GitHub для Pages):

![Workflows](workflows.png)

#### 4. Декілька завдань
У `Python tests` два завдання, які виконуються паралельно: `Run tests` запускає тести, `Check coverage` перевіряє, що покриття не менше 90%. Обидва виконались успішно ([посилання на запуск](https://github.com/AlCaOV/OOP/actions/runs/47914556830)):

![Завдання](jobs.png)

У `Manual workflow` завдання виконуються по черзі: `lab` чекає на `hello` через `needs: hello`.

#### 5. Умови
Крок виконується тільки при запуску за розкладом:
```yml
- name: Schedule message
  if: github.event_name == 'schedule'
  run: echo "Запуск за розкладом"
```
При запуску через push цей крок був пропущений (`skipped`), решта виконались.

У `Manual workflow` умова залежить від параметра — привітання виводиться, тільки якщо ім'я змінили:
```yml
- name: Send greeting
  if: github.event.inputs.name != 'Executer'
  env:
    NAME: ${{ github.event.inputs.name }}
  run: echo "Hello $NAME"
```

#### 6. Баджі
Баджі обох Workflow додав на початок цього звіту і в головний [README.md](../../../README.md).

---
### Висновок:
- **Що зроблено:** створив два Workflow, автоматичний запуск тестів і перевірку покриття, розклад, ручний запуск з параметром, умови та баджі.
- **Чи досягнуто мети:** так.
- **Нові знання:** структура Workflow, тригери `push`, `schedule`, `workflow_dispatch`, завдання і кроки, умови `if`, баджі.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** усі завдання з :star: виконано, додаткову інтеграцію з Codecov не робив.
- **Складності:** немає.
- **Feedback:** зручно, що тести запускаються самі після кожного push.
- **Suggestions:** немає.
