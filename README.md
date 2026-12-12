# Django REST Framework Boilerplate

A minimal starting point for a Django REST Framework API, running on PostgreSQL in Docker.

## API documentation

For the frontend: endpoints, request and response formats, WebSocket events and error texts are described in [docs/README.md](docs/README.md).

## Stack

- Python 3.11, Django 4.2+, Django REST Framework
- PostgreSQL 15
- Token authentication (`rest_framework.authtoken`)
- OpenAPI schema and Swagger UI via `drf-spectacular`
- `django-filter`, `django-cors-headers`, `django-environ`, `whitenoise`
- Ruff for linting (config in `pyproject.toml`)

## Getting started

### 1. Clone the repository

```bash
git clone git@github.com:MykytaDiadiunov/django-rest-framework-boilerplate.git
cd django-rest-framework-boilerplate
```

### 2. Create a `.env` file

Create a `.env` file in the project root. Both the `db` and `backend` containers read it.

```env
DEBUG=True
SECRET_KEY=change-me
ALLOWED_HOSTS=*

POSTGRES_DB=app_db
POSTGRES_USER=app_user
POSTGRES_PASSWORD=password
POSTGRES_HOST=db
POSTGRES_PORT=5432

DJANGO_SUPERUSER_USERNAME=root
DJANGO_SUPERUSER_PASSWORD=root
DJANGO_SUPERUSER_EMAIL=root@root.com
```

`POSTGRES_HOST` must be `db` (the compose service name) when you run in Docker. If you leave out `DJANGO_SUPERUSER_USERNAME` or `DJANGO_SUPERUSER_PASSWORD`, no superuser is created.

### 3. Start the stack

```bash
docker compose up --build
```

On startup, the entrypoint collects static files, runs migrations, and creates the superuser if it doesn't exist yet. The API is then served at http://localhost:8000.

## Useful URLs

| URL | Description |
| --- | --- |
| http://localhost:8000/api/docs/ | Swagger UI |
| http://localhost:8000/api/schema/ | OpenAPI schema |
| http://localhost:8000/admin/ | Django admin |

## API

All endpoints are under `/api/v1/user/`. Authenticated endpoints need this header:

```
Authorization: Token <token>
```

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| POST | `register/` | No | Create a user (`username`, `password`). Returns the user with `auth_token`. |
| POST | `login/` | No | Log in with `username` and `password`. Returns the user with `auth_token`. |
| GET | `current/` | Yes | The current user, including `auth_token`. |
| DELETE | `logout/` | Yes | Delete the current user's token. |
| GET | `/` (root) | Yes | List users. |
| GET | `<id>/` | Yes | Get one user. |

## Common commands

```bash
docker compose exec backend python manage.py makemigrations
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py test
ruff check .
```

## Project structure

```
core/      # settings, root URLs, WSGI/ASGI
user/      # auth and user endpoints (serializers/, views/, urls.py)
entrypoint.sh  # collectstatic, migrate, create superuser
```
