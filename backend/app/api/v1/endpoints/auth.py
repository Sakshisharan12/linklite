from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.settings import settings
from app.database import get_db
from app.models.user import User
from app.repositories.user import user_repo
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserResponse, GoogleAuthRequest
from app.services.auth import (
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
)

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: UserCreate
) -> Any:
    """Register a new user account."""
    user = await user_repo.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists.",
        )
    
    # Hash password before storing
    hashed_password = get_password_hash(user_in.password)
    # We create the user. In the UserCreate schema we override password with hashed password
    new_user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        is_active=True
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
async def login(
    db: AsyncSession = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """OAuth2 compatible token login, retrieve access token for future requests."""
    user = await user_repo.get_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account"
        )
        
    return Token(
        access_token=create_access_token(subject=str(user.id)),
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
async def read_user_me(
    current_user: User = Depends(get_current_user)
) -> Any:
    """Fetch profile data of the currently authenticated user."""
    return current_user


@router.post("/google", response_model=Token)
async def google_auth(
    *,
    db: AsyncSession = Depends(get_db),
    payload: GoogleAuthRequest
) -> Any:
    """Verifies Google OAuth2 token and exchanges it for a LinkLite access token."""
    email = None
    
    # 1. Dev Mock Fallback for local integration tests
    if settings.ENVIRONMENT == "development" and payload.id_token == "mock-google-token":
        email = "google-test-user@example.com"
    else:
        # 2. Query Google's token verification service
        import httpx
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(
                    f"https://oauth2.googleapis.com/tokeninfo?id_token={payload.id_token}"
                )
                if res.status_code != 200:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid Google OAuth2 token signature."
                    )
                token_info = res.json()
                
                # Verify audience matches our Client ID
                if settings.GOOGLE_CLIENT_ID and token_info.get("aud") != settings.GOOGLE_CLIENT_ID:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Google token client ID mismatch."
                    )
                
                email = token_info.get("email")
                if not email:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Google token does not contain email claim."
                    )
        except httpx.HTTPError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to contact Google OAuth servers: {str(e)}"
            )

    # 3. Retrieve or create user record
    user = await user_repo.get_by_email(db, email=email)
    if not user:
        # Auto-create user for Google signup
        user = User(
            email=email,
            hashed_password="",  # No password login permitted
            is_active=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account."
        )

    # 4. Issue LinkLite JWT Access Token
    return Token(
        access_token=create_access_token(subject=str(user.id)),
        token_type="bearer"
    )
