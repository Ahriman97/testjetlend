.PHONY: migrate superuser lint test dev

migrate:
	poetry run python manage.py migrate

superuser: migrate
	poetry run python manage.py ensure_superuser

lint:
	poetry run ruff check .

test:
	poetry run pytest

dev:
	docker compose up --build
