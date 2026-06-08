.PHONY: help install test lint run stop setup-gdrive clean migrate install-hooks

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
	awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:    ## Instala dependencias con uv
	uv sync

migrate:    ## Ejecuta migraciones de Django
	uv run python manage.py makemigrations && uv run python manage.py migrate

test:       ## Ejecuta tests
	uv run pytest -v

lint:       ## Ejecuta linter
	uv run ruff check .

run:        ## Levanta la aplicación en http://localhost:8000
	uv run uvicorn vet_test.asgi:application --reload --host 0.0.0.0 --port 8000

stop:       ## Detiene la aplicación
	-pkill -f "uvicorn vet_test.asgi" 2>/dev/null; echo "Aplicacion detenida"

setup-gdrive: ## Configura autenticacion Google Drive
	uv run python manage.py setup_google_drive

install-hooks: ## Instala hooks de pre-commit
	uv run pre-commit install

clean:      ## Limpia archivos temporales
	rm -rf .venv/ __pycache__/ .pytest_cache/ */__pycache__/ */*/__pycache__/
	rm -f db.sqlite3
