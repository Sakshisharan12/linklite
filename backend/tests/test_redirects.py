from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from fastapi import status


async def get_auth_headers(client: AsyncClient, email: str = "test@example.com") -> dict:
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
async def test_redirect_standard_link(client: AsyncClient):
    """Test standard GET redirect returns 302 Found."""
    headers = await get_auth_headers(client, "redirect@example.com")
    
    # Create standard link
    create_res = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://www.google.com"},
        headers=headers
    )
    short_code = create_res.json()["short_code"]
    
    # Query redirect (we tell HTTPX client not to follow redirects to check headers)
    response = await client.get(f"/r/{short_code}", follow_redirects=False)
    assert response.status_code == status.HTTP_302_FOUND
    assert response.headers["Location"] == "https://www.google.com"


@pytest.mark.asyncio
async def test_redirect_expired_link(client: AsyncClient):
    """Test redirection to an expired link returns HTTP 410."""
    headers = await get_auth_headers(client, "expired@example.com")
    
    # Create link expired 10 minutes ago
    past_expiry = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()
    create_res = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://google.com", "expires_at": past_expiry},
        headers=headers
    )
    short_code = create_res.json()["short_code"]
    
    # Query redirect
    response = await client.get(f"/r/{short_code}", follow_redirects=False)
    assert response.status_code == status.HTTP_410_GONE
    assert response.json()["detail"] == "This short link has expired."


@pytest.mark.asyncio
async def test_redirect_password_protected_link(client: AsyncClient):
    """Test that querying a password protected link redirects to frontend unlock UI."""
    headers = await get_auth_headers(client, "passredirect@example.com")
    
    # Create protected link
    create_res = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://google.com", "password": "mypassword"},
        headers=headers
    )
    short_code = create_res.json()["short_code"]
    
    # Query redirect
    response = await client.get(f"/r/{short_code}", follow_redirects=False)
    assert response.status_code == status.HTTP_302_FOUND
    # Should redirect to frontend unlock UI
    assert "/unlock/" in response.headers["Location"]


@pytest.mark.asyncio
async def test_redirect_with_unlock_token(client: AsyncClient):
    """Test redirection with a valid unlock token is successful."""
    headers = await get_auth_headers(client, "tokenredirect@example.com")
    
    # Create protected link
    create_res = await client.post(
        "/api/v1/links/",
        json={"original_url": "https://www.google.com", "password": "mypassword"},
        headers=headers
    )
    short_code = create_res.json()["short_code"]
    
    # Unlock to get token
    unlock_res = await client.post(
        f"/api/v1/links/{short_code}/unlock",
        json={"password": "mypassword"}
    )
    unlock_token = unlock_res.json()["access_token"]
    
    # Query redirect with token
    response = await client.get(f"/r/{short_code}?token={unlock_token}", follow_redirects=False)
    assert response.status_code == status.HTTP_302_FOUND
    assert response.headers["Location"] == "https://www.google.com"
