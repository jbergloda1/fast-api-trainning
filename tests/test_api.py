import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.core.config import settings

@pytest.mark.asyncio
async def test_create_user(client: AsyncClient, db: AsyncSession):
    response = await client.post(
        f"{settings.API_V1_STR}/users/",
        json={
            "email": "test@example.com",
            "password": "test123",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

@pytest.mark.asyncio
async def test_create_product(client: AsyncClient, db: AsyncSession):
    response = await client.post(
        f"{settings.API_V1_STR}/products/",
        json={
            "name": "Test Product",
            "description": "Test Description",
            "price": 99.99,
            "stock": 10
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Product"
    assert "id" in data