import pytest
from httpx import AsyncClient
from fastapi import status

@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient):
    """Test registering a new user account successfully."""
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "testuser@example.com", "password": "securepassword123"}
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert "id" in data
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Test that duplicate email registration returns HTTP 400."""
    # 1st signup
    await client.post(
        "/api/v1/auth/register",
        json={"email": "duplicate@example.com", "password": "securepassword123"}
    )
    
    # 2nd duplicate signup
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "duplicate@example.com", "password": "anotherpassword123"}
      )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "A user with this email address already exists."


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """Test logging in and receiving a JWT token."""
    # Register user
    await client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "securepassword123"}
    )
    
    # Login
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "login@example.com", "password": "securepassword123"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """Test that login fails with incorrect password."""
    await client.post(
        "/api/v1/auth/register",
        json={"email": "invalid@example.com", "password": "securepassword123"}
    )
    
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "invalid@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.asyncio
async def test_read_me_unauthorized(client: AsyncClient):
    """Test that querying profile profile without auth token returns HTTP 401."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_google_login_success(client: AsyncClient):
    """Test logging in via Google OAuth2 with a mock token."""
    response = await client.post(
        "/api/v1/auth/google",
        json={"id_token": "mock-google-token"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
