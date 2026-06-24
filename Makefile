.PHONY: migrate superuser lint

migrate:
	poetry run python manage.py migrate

superuser: migrate
	poetry run python manage.py ensure_superuser

lint:
	poetry run ruff check .
