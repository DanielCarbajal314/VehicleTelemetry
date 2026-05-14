include .env
export

.PHONY: install-python up down logs psql add-migration integration-test simulator-start simulator-stop start-demo

install-python:
	@docker compose exec backend bash -c "uv add ${name}"
	@docker compose cp backend:/code/pyproject.toml ./backend/pyproject.toml
	@docker compose cp backend:/code/uv.lock ./backend/uv.lock

up:
	docker compose up -d

down:
	docker compose down -v
	docker compose down simulator -v

logs:
	docker compose logs -f

psql:
	docker compose exec postgres psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

add-migration:
	@docker compose exec backend bash -c "uv run alembic revision --autogenerate -m '${name}'"

integration-test:
	@docker compose exec backend bash -c "uv run pytest src/test -v"

simulator-start:
	docker compose --profile simulator up -d --force-recreate simulator

simulator-stop:
	docker compose --profile simulator stop simulator

start-demo: up simulator-start