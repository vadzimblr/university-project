.PHONY: help env up down restart logs ps shell db-create db-drop db-list

COMPOSE = docker-compose
POSTGRES_COMPOSE = ../postgres/docker-compose.yaml
POSTGRES_ENV = ../postgres/.env
KC_ENV = .env

help:
	@echo "Available commands:"
	@echo "  env        - Create .env from .env.example if missing"
	@echo "  up         - Start Keycloak"
	@echo "  down       - Stop Keycloak"
	@echo "  restart    - Restart Keycloak"
	@echo "  logs       - Follow Keycloak logs"
	@echo "  ps         - Show containers"
	@echo "  shell      - Shell into Keycloak container"
	@echo "  db-create  - Create Keycloak database in existing Postgres"
	@echo "  db-drop    - Drop Keycloak database in existing Postgres"
	@echo "  db-list    - List Postgres databases"

env:
	@test -f .env || cp .env.example .env

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) restart keycloak

logs:
	$(COMPOSE) logs -f keycloak

ps:
	$(COMPOSE) ps

shell:
	$(COMPOSE) exec keycloak /bin/sh

db-create:
	@db_name=$$(grep -E '^KC_DB_URL_DATABASE=' $(KC_ENV) | cut -d '=' -f2); \
	if [ -z "$$db_name" ]; then db_name=keycloak; fi; \
	pg_user=$$(grep -E '^POSTGRES_USER=' $(POSTGRES_ENV) | cut -d '=' -f2); \
	if [ -z "$$pg_user" ]; then pg_user=postgres; fi; \
	$(COMPOSE) -f $(POSTGRES_COMPOSE) exec postgres createdb -U $$pg_user $$db_name

db-drop:
	@db_name=$$(grep -E '^KC_DB_URL_DATABASE=' $(KC_ENV) | cut -d '=' -f2); \
	if [ -z "$$db_name" ]; then db_name=keycloak; fi; \
	pg_user=$$(grep -E '^POSTGRES_USER=' $(POSTGRES_ENV) | cut -d '=' -f2); \
	if [ -z "$$pg_user" ]; then pg_user=postgres; fi; \
	$(COMPOSE) -f $(POSTGRES_COMPOSE) exec postgres dropdb -U $$pg_user $$db_name

db-list:
	@pg_user=$$(grep -E '^POSTGRES_USER=' $(POSTGRES_ENV) | cut -d '=' -f2); \
	if [ -z "$$pg_user" ]; then pg_user=postgres; fi; \
	$(COMPOSE) -f $(POSTGRES_COMPOSE) exec postgres psql -U $$pg_user -c "\l"
