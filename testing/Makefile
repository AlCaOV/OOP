.PHONY: install lab2 lab3 lab4 unit integration coverage

install:
	poetry install

lab2:
	cd labs/lab_2 && poetry run pytest -v

lab3:
	cd labs/lab_3 && poetry run pytest -v

lab4:
	cd labs/lab_4 && poetry run pytest -v

unit:
	cd labs/lab_2 && poetry run pytest -m unit -v

integration:
	cd labs/lab_4 && poetry run pytest -m integration -v

coverage:
	cd labs/lab_3 && poetry run pytest --cov=app --cov-branch --cov-report=term-missing --cov-fail-under=90
