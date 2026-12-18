.PHONY: help portal portal-build up down logs

COMPOSE = docker compose -f platform/compose/docker-compose.yml

help:
	@echo "Targets:"
	@echo "  up            Sobe a plataforma (Prometheus, ...)"
	@echo "  down          Derruba a plataforma (mantém os dados)"
	@echo "  logs          Segue os logs dos containers"
	@echo "  portal        Sobe o portal de conhecimento em http://localhost:8000"
	@echo "  portal-build  Gera o site estático em portal/site"

portal:
	uv run --only-group portal mkdocs serve -f portal/mkdocs.yml

portal-build:
	uv run --only-group portal mkdocs build -f portal/mkdocs.yml

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f
