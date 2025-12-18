# Django Docker Boilerplate

A production-ready Django boilerplate with Docker, PostgreSQL, Redis, Celery, and Django REST Framework.

## Features

- **Django 5.1** with Python 3.12
- **PostgreSQL** database
- **Redis** for caching and Celery broker
- **Celery** for async task processing
- **Django REST Framework** for API development
- **JWT Authentication** with djangorestframework-simplejwt
- **Custom User model** with email-based authentication
- **Docker & Docker Compose** setup
- **Poetry** for dependency management
- **Code Quality Tools**: Black, isort, Ruff, pre-commit hooks
- **Comprehensive test suite** with pytest and 90%+ coverage
- **Service-Selector pattern** for clean architecture

## Project Structure

```
.
├── src/
│   ├── apps/
│   │   ├── common/       # Shared models and utilities
│   │   └── users/        # User authentication and management
│   ├── core/             # Django settings and configuration
│   └── manage.py
├── docker-compose.yml
├── Dockerfile
└── pyproject.toml
```

## Prerequisites

- Docker and Docker Compose
- Make (optional, for convenience commands)

## Getting Started

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd django_docker_boilerplate
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```
   Update the `.env` file with your configuration.

3. **Build and start containers**
   ```bash
   docker-compose up --build
   ```

4. **Run migrations**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

6. **Access the application**
   - Web: http://localhost:8000
   - Admin: http://localhost:8000/admin

## Development

### Using Make commands

```bash
make build          # Build Docker images
make up             # Start containers
make down           # Stop containers
make logs           # View logs
make shell          # Django shell
make migrate        # Run migrations
make makemigrations # Create migrations
make test           # Run tests
```

### Running commands manually

```bash
# Django commands
docker-compose exec web python manage.py <command>

# Run tests
docker-compose exec web pytest

# Access Django shell
docker-compose exec web python manage.py shell
```

## API Endpoints

### Authentication
- `POST /api/register/` - Register new user (public)
- `POST /api/login/` - Login with email/password, returns JWT tokens (public)
- `POST /api/token/refresh/` - Refresh access token (public)
- `POST /api/logout/` - Logout and blacklist refresh token (authenticated)

### Users
- `GET /api/me/` - Get current logged-in user (authenticated)
- `GET /api/{user_id}/` - Get user by ID (authenticated)
- `PATCH /api/{user_id}/` - Update user by ID (authenticated)
- `DELETE /api/{user_id}/` - Delete user by ID (authenticated)

### Example: Authentication Flow

```bash
# 1. Register a new user
curl -X POST http://localhost:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123",
    "first_name": "John",
    "last_name": "Doe"
  }'

# 2. Login to get JWT tokens
curl -X POST http://localhost:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }'

# Response: {"access": "...", "refresh": "..."}

# 3. Use access token for authenticated requests
curl -X GET http://localhost:8000/api/me/ \
  -H "Authorization: Bearer <access_token>"

# 4. Refresh access token when expired
curl -X POST http://localhost:8000/api/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "<refresh_token>"}'
```

## Environment Variables

Key environment variables (see `.env.example` for full list):

- `DEBUG` - Debug mode (True/False)
- `SECRET_KEY` - Django secret key
- `DATABASE_URL` - PostgreSQL connection string
- `CELERY_BROKER_URL` - Redis URL for Celery
- `ALLOWED_HOSTS` - Comma-separated allowed hosts

## Testing

Run tests with:
```bash
make test
# or
docker-compose exec web sh -c "cd src && pytest"
```

Run tests with coverage:
```bash
docker-compose exec web sh -c "cd src && pytest --cov=. --cov-report=html"
```

## Code Quality & Formatting

This project uses **Black**, **isort**, and **Ruff** for code formatting and linting.

### Quick Commands

```bash
# Format all code (isort + black)
make format

# Check for linting issues
make lint

# Fix linting issues automatically
make lint-fix

# Run all code quality checks
make format && make lint-fix && make test
```

### Pre-commit Hooks (Recommended)

Pre-commit hooks automatically format and lint your code before each commit. Since git runs on your **host machine**, you need to install pre-commit there.

#### Option 1: Install on Host Machine (Recommended)

**Prerequisites:** Python 3.8+ installed on your host machine

**Linux/Mac:**
```bash
chmod +x setup-precommit.sh
./setup-precommit.sh
```

**Windows:**
```bash
setup-precommit.bat
```

**Or manually:**
```bash
# Install pre-commit
pip install pre-commit

# Install git hooks
pre-commit install

# Test it (optional)
pre-commit run --all-files
```

#### Option 2: Docker-based Hooks (Alternative)

If you don't want to install Python on your host, you can use Docker-based hooks:

```bash
# Use Docker-based pre-commit config
cp .pre-commit-config-docker.yaml .pre-commit-config.yaml

# Install pre-commit (you still need Python for this)
pip install pre-commit
pre-commit install
```

**Note:** This approach requires Docker containers to be running during commits.

#### What Pre-commit Does

Once installed, pre-commit will automatically run on `git commit` and will:
- Remove trailing whitespace
- Fix end-of-file issues
- Format code with Black (line length: 100)
- Sort imports with isort
- Lint with Ruff (auto-fix enabled)

If any check fails, the commit will be blocked and you'll need to fix the issues.

### Manual Commands

```bash
# Format with Black
docker-compose exec web sh -c "cd src && black ."

# Sort imports with isort
docker-compose exec web sh -c "cd src && isort ."

# Lint with Ruff
docker-compose exec web sh -c "cd src && ruff check ."

# Lint and auto-fix with Ruff
docker-compose exec web sh -c "cd src && ruff check --fix ."
```

### Configuration

All tools are configured in `pyproject.toml`:
- **Black**: Line length 100, Python 3.12
- **isort**: Black-compatible profile
- **Ruff**: Fast Python linter with auto-fix

### Development Workflow

```bash
# 1. Make your code changes
# 2. Format and lint
make format
make lint-fix

# 3. Run tests
make test

# 4. Commit (pre-commit runs automatically if installed)
git add .
git commit -m "Your commit message"
```

## Available Make Commands

```bash
make help              # Show all available commands
make build             # Build Docker images
make up                # Start containers in background
make dev               # Start containers in foreground
make down              # Stop containers
make restart           # Restart containers
make logs              # View container logs
make migrations        # Create new migrations
make migrate           # Apply migrations
make superuser         # Create Django superuser
make shell             # Enter Django shell
make test              # Run tests
make format            # Format code (black + isort)
make lint              # Check code with ruff
make lint-fix          # Auto-fix linting issues
make pre-commit-install    # Install pre-commit hooks
make pre-commit-run        # Run pre-commit on all files
make add pkg=<name>    # Add package with poetry
make remove pkg=<name> # Remove package with poetry
make clean             # Remove volumes and cache
```

## License

MIT License
