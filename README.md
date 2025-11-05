# FastAPI Project with Celery

This is a demo project showcasing the integration of FastAPI with Celery, including user and product CRUD operations, running in Docker containers.

## Features

- FastAPI REST API with async SQLAlchemy
- User authentication with JWT
- CRUD operations for Users and Products
- Celery background tasks
- Flower for monitoring Celery tasks
- Docker containerization
- PostgreSQL database
- Redis for Celery broker/backend
- Pytest for testing

## Prerequisites

- Docker
- Docker Compose

## Setup

1. Clone the repository
2. Create a `.env` file (use the provided example)
3. Build and run the containers:

```bash
docker-compose up --build
```

The following services will be available:

- FastAPI application: http://localhost:8000
- Flower dashboard: http://localhost:5555
- API Documentation: http://localhost:8000/docs

## API Endpoints

### Users
- POST /api/v1/users/ - Create user (superuser only)
- GET /api/v1/users/ - List users (superuser only)
- GET /api/v1/users/{user_id} - Get user details
- PUT /api/v1/users/{user_id} - Update user (superuser only)
- DELETE /api/v1/users/{user_id} - Delete user (superuser only)

### Products
- POST /api/v1/products/ - Create product
- GET /api/v1/products/ - List products
- GET /api/v1/products/{product_id} - Get product details
- PUT /api/v1/products/{product_id} - Update product
- DELETE /api/v1/products/{product_id} - Delete product

## Running Tests

```bash
# Run tests
pytest tests/
```

## Background Tasks

The application includes Celery tasks for:
- Updating product stock
- Sending low stock alerts

Monitor these tasks using the Flower dashboard at http://localhost:5555

## Project Structure

```
.
├── app
│   ├── api
│   │   ├── deps.py
│   │   └── endpoints
│   │       ├── products.py
│   │       └── users.py
│   ├── core
│   │   ├── config.py
│   │   └── database.py
│   ├── models
│   │   ├── product.py
│   │   └── user.py
│   ├── schemas
│   │   ├── product.py
│   │   └── user.py
│   └── tasks
│       ├── celery_app.py
│       └── product_tasks.py
├── tests
│   ├── conftest.py
│   └── test_api.py
├── .env
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```