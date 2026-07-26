.PHONY: help build up down restart logs migrate migrations createsuperuser test seed shell backup clean

# Detectar comando de docker compose (V2 utiliza "docker compose", V1 utiliza "docker-compose")
DOCKER_COMPOSE := docker compose

help:
	@echo ========================================================================
	@echo                        VET-LAB ANA - MAKEFILE                           
	@echo ========================================================================
	@echo  Comandos disponibles:
	@echo   make build          - Compila las imagenes de Docker (Multi-stage).
	@echo   make up             - Levanta los contenedores en segundo plano.
	@echo   make down           - Apaga los contenedores activos y limpia red.
	@echo   make restart        - Reinicia todos los servicios del proyecto.
	@echo   make logs           - Muestra la salida de logs en tiempo real.
	@echo   make migrate        - Ejecuta las migraciones en la base de datos.
	@echo   make migrations     - Crea nuevas migraciones basadas en los modelos.
	@echo   make createsuperuser- Crea un usuario administrador para Django.
	@echo   make test           - Corre la suite completa de pruebas unitarias.
	@echo   make seed           - Puebla la base de datos con datos y usuarios de prueba.
	@echo   make shell          - Abre la consola interactiva (shell) de Django.
	@echo   make backup         - Ejecuta el respaldo automatizado de la BD PostgreSQL.
	@echo   make clean          - Apaga servicios y borra volumenes de persistencia.
	@echo ========================================================================

build:
	$(DOCKER_COMPOSE) build

up:
	$(DOCKER_COMPOSE) up -d

down:
	$(DOCKER_COMPOSE) down

restart:
	$(DOCKER_COMPOSE) restart

logs:
	$(DOCKER_COMPOSE) logs -f

migrate:
	$(DOCKER_COMPOSE) exec web python manage.py migrate

migrations:
	$(DOCKER_COMPOSE) exec web python manage.py makemigrations

createsuperuser:
	$(DOCKER_COMPOSE) exec web python manage.py createsuperuser

test:
	$(DOCKER_COMPOSE) exec web python manage.py test

seed:
	$(DOCKER_COMPOSE) exec web python manage.py seed_db

shell:
	$(DOCKER_COMPOSE) exec web python manage.py shell

backup:
	bash scripts/backup.sh

clean:
	$(DOCKER_COMPOSE) down -v --remove-orphans

