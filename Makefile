# Project variables
COMPOSE_FILE=docker-compose.yml
EXEC_WEB=docker exec -it mysite_web_boilerplate
MANAGE_PY=python src/manage.py

.PHONY: help build up down restart logs migrate migrations superuser shell test clean format lint pre-commit-install

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker images
	docker compose -f $(COMPOSE_FILE) build

up: ## Start containers in background
	docker compose -f $(COMPOSE_FILE) up -d

dev: ## Start containers in foreground/dev
	docker compose -f $(COMPOSE_FILE) up --build

down: ## Stop and remove containers
	docker compose -f $(COMPOSE_FILE) down

restart: down up ## Restart containers

logs: ## View container logs
	docker compose -f $(COMPOSE_FILE) logs -f

migrations: ## Create new migrations based on model changes
	$(EXEC_WEB) $(MANAGE_PY) makemigrations

migrate: ## Apply migrations to the database
	$(EXEC_WEB) $(MANAGE_PY) migrate

superuser: ## Create a Django superuser
	$(EXEC_WEB) $(MANAGE_PY) createsuperuser

shell: ## Enter Django shell
	$(EXEC_WEB) $(MANAGE_PY) shell

test: ## Run tests
	$(EXEC_WEB) sh -c "cd src && pytest"

add: ## Add a package using poetry inside the container (usage: make add pkg=name)
	$(EXEC_WEB) poetry add $(pkg)

remove: ## Remove a package (usage: make remove pkg=name)
	$(EXEC_WEB) poetry remove $(pkg)

clean: ## Remove docker volumes and pyc files
	docker compose -f $(COMPOSE_FILE) down -v
	find . -type d -name "__pycache__" -exec rm -rf {} +

format: ## Format code with black and isort
	$(EXEC_WEB) sh -c "cd src && black . && isort ."

lint: ## Lint code with ruff
	$(EXEC_WEB) sh -c "cd src && ruff check ."

lint-fix: ## Lint and auto-fix with ruff
	$(EXEC_WEB) sh -c "cd src && ruff check --fix ."

pre-commit-install: ## Install pre-commit hooks (run on host, not Docker)
	@echo "⚠️  Pre-commit hooks should be installed on your HOST machine, not in Docker."
	@echo "Run one of these on your host machine:"
	@echo "  - Linux/Mac: ./setup-precommit.sh"
	@echo "  - Windows: setup-precommit.bat"
	@echo "  - Manual: pip install pre-commit && pre-commit install"

pre-commit-run: ## Run pre-commit on all files via Docker
	@echo "Running pre-commit checks via Docker..."
	$(EXEC_WEB) sh -c "cd src && black . && isort . && ruff check --fix ."
