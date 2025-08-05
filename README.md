# Task Management API

A task management REST API built with FastAPI and PostgreSQL.

## Architecture

This project uses Clean Architecture pattern with the following layers:

- Domain Layer - Business entities and rules
- Application Layer - Use cases and business logic 
- Infrastructure Layer - Database and external services
- Presentation Layer - API routes and schemas

## Features

- JWT Authentication with refresh tokens
- Full CRUD operations for tasks
- Task filtering and sorting
- User statistics
- PostgreSQL with async SQLAlchemy
- Database migrations with Alembic
- Docker support

## Quick Start

### Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000` with docs at `/docs`.

### Local Development

```bash
poetry install
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user info

### Tasks
- `POST /api/v1/tasks/` - Create task
- `GET /api/v1/tasks/` - Get user tasks (with filtering)
- `GET /api/v1/tasks/{task_id}` - Get specific task
- `PUT /api/v1/tasks/{task_id}` - Update task
- `PATCH /api/v1/tasks/{task_id}/complete` - Mark as completed
- `PATCH /api/v1/tasks/{task_id}/in-progress` - Mark as in progress
- `DELETE /api/v1/tasks/{task_id}` - Delete task
- `GET /api/v1/tasks/statistics` - Get task statistics

## Configuration

```bash
# Database
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=taskmanager

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
APP_NAME=Task Management API
DEBUG=false
```

## Technology Stack

- FastAPI - Web framework
- SQLAlchemy - ORM
- PostgreSQL - Database
- Alembic - Migrations
- Docker - Containerization
- JWT - Authentication
- Pydantic - Data validation