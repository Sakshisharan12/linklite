import pytest
from httpx import AsyncClient
from fastapi import status


async def get_auth_headers(client: AsyncClient, email: str = "test@example.com") -> dict:
    """Helper to register and login a user, returning Authorization headers."""
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "securepassword123"}
    )
    res = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "securepassword123"}
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_link_success(client: AsyncClient):
    """Test creating a short link successfully."""
    headers = await get_auth_headers(client, "create@example.com")
    
    response = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://www.google.com"},
        headers=headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["original_url"] == "https://www.google.com"
    assert "short_code" in data
    assert "short_url" in data
    assert data["is_password_protected"] is False


@pytest.mark.asyncio
async def test_create_link_invalid_url(client: AsyncClient):
    """Test that creating a link with an invalid URL schema returns HTTP 422."""
    headers = await get_auth_headers(client, "invalidurl@example.com")
    
    response = await client.post(
        "/api/v1/links/",
        json={"original_url": "not-a-valid-url"},
        headers=headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@pytest.mark.asyncio
async def test_create_link_custom_alias_conflict(client: AsyncClient):
    """Test that using an alias that is already active returns HTTP 400."""
    headers = await get_auth_headers(client, "alias@example.com")
    
    # 1st creation
    await client.post(
        "/api/v1/links/",
        json={"original_url": "https://google.com", "custom_alias": "testalias"},
        headers=headers
    )
    
    # 2nd creation with duplicate alias
    response = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://yahoo.com", "custom_alias": "testalias"},
        headers=headers
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "This custom alias is already in use."


@pytest.mark.asyncio
async def test_list_user_links(client: AsyncClient):
    """Test retrieving user's links list."""
    headers = await get_auth_headers(client, "list@example.com")
    
    # Create two links
    await client.post(
        "/api/v1/links/",
        json={"original_url": "https://google.com"},
        headers=headers
    )
    await client.post(
        "/api/v1/links/",
        json={"original_url": "https://github.com"},
        headers=headers
    )
    
    # List links
    response = await client.get("/api/v1/links/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    assert {l["original_url"] for l in data} == {"https://google.com", "https://github.com"}


@pytest.mark.asyncio
async def test_unlock_password_protected_link(client: AsyncClient):
    """Test unlocking a password protected link returns a valid token."""
    headers = await get_auth_headers(client, "lock@example.com")
    
    # Create password-protected link
    create_res = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://google.com", "password": "securelock123"},
        headers=headers
    )
    short_code = create_res.json()["short_code"]
    
    # Unlock with correct password
    unlock_res = await client.post(
        f"/api/v1/links/{short_code}/unlock",
        json={"password": "securelock123"}
    )
    assert unlock_res.status_code == status.HTTP_200_OK
    assert "access_token" in unlock_res.json()
    
    # Unlock with wrong password
    wrong_unlock_res = await client.post(
        f"/api/v1/links/{short_code}/unlock",
        json={"password": "wrongpassword"}
    )
    assert wrong_unlock_res.status_code == status.HTTP_400_BAD_REQUEST
