from datetime import datetime, timedelta, timezone
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.settings import settings
from app.database import get_db
from app.models.user import User
from app.repositories.link import link_repo
from app.schemas.link import LinkCreate, LinkResponse, LinkUnlock, LinkUpdate
from app.schemas.token import Token
from app.services.auth import get_current_user
from app.services.link import LinkService

router = APIRouter()


@router.post("/", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
async def create_link(
    *,
    db: AsyncSession = Depends(get_db),
    link_in: LinkCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Create a new short link."""
    return await LinkService.create_link(db, link_in, user_id=str(current_user.id))


@router.get("/", response_model=List[LinkResponse])
async def list_links(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Retrieve the current user's short links (with optional search filter)."""
    if search:
        links = await link_repo.search_user_links(
            db,
            user_id=str(current_user.id),
            search_query=search,
            skip=skip,
            limit=limit
        )
    else:
        links = await link_repo.get_user_links(
            db,
            user_id=str(current_user.id),
            skip=skip,
            limit=limit
        )
    return links


@router.get("/{link_id}", response_model=LinkResponse)
async def get_link(
    *,
    db: AsyncSession = Depends(get_db),
    link_id: str,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Fetch details of a specific short link by ID."""
    link = await link_repo.get(db, id=link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link not found."
        )
    if str(link.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this link."
        )
    return link


@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    *,
    db: AsyncSession = Depends(get_db),
    link_id: str,
    current_user: User = Depends(get_current_user)
) -> None:
    """Delete a short link and invalidate its cache entries."""
    link = await link_repo.get(db, id=link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link not found."
        )
    if str(link.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this link."
        )
    
    # Cache Invalidation before DB deletion
    await LinkService.invalidate_cache(link.short_code, link.custom_alias)
    await link_repo.remove(db, id=link_id)
    return


@router.post("/{short_code}/unlock", response_model=Token)
async def unlock_link(
    *,
    db: AsyncSession = Depends(get_db),
    short_code: str,
    payload: LinkUnlock
) -> Any:
    """Unlocks a password-protected URL, returning a short-lived single-use redirection token."""
    link = await LinkService.resolve_link(db, short_code)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short code not found."
        )
    if not link.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This link is not password protected."
        )
    
    # Verify password
    is_valid = await LinkService.verify_link_password(link, payload.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password."
        )

    # Generate a short-lived single-use unlock token (valid for 60 seconds)
    expire = datetime.now(timezone.utc) + timedelta(seconds=60)
    token_claims = {"exp": expire, "unlock": str(link.id)}
    unlock_token = jwt.encode(
        token_claims,
        settings.SECRET_KEY,
        algorithm="HS256"
    )
    return Token(access_token=unlock_token, token_type="bearer")
