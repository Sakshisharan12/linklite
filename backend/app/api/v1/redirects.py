from datetime import datetime, timezone
import logging
from typing import Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.settings import settings
from app.database import get_db
from app.services.link import LinkService
from app.services.analytics import AnalyticsService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{short_code}", response_class=RedirectResponse)
async def redirect_url(
    short_code: str,
    request: Request,
    background_tasks: BackgroundTasks,
    token: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> RedirectResponse:
    """Resolves short code, validates access, runs async analytics logging, and redirects to target URL."""
    # 1. Resolve short code (uses Cache-Aside lookup)
    link = await LinkService.resolve_link(db, short_code)
    if not link or not link.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The requested short link does not exist or has been deactivated."
        )

    # 2. Check Expiration
    if link.expires_at:
        expires_at_utc = link.expires_at
        if expires_at_utc.tzinfo is None:
            expires_at_utc = expires_at_utc.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > expires_at_utc:
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This short link has expired."
            )

    # 3. Check Password Protection
    if link.password_hash:
        unlocked = False
        if token:
            try:
                # Decrypt the single-use unlock token
                payload = jwt.decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=["HS256"]
                )
                if payload.get("unlock") == str(link.id):
                    unlocked = True
            except JWTError:
                pass  # Token validation failed

        if not unlocked:
            # Redirect to the frontend page to prompt user for password
            unlock_redirect_url = f"{settings.FRONTEND_URL}/unlock/{short_code}"
            return RedirectResponse(
                url=unlock_redirect_url,
                status_code=status.HTTP_302_FOUND
            )

    # 4. Extract Request Headers for Analytics
    # Support reverse proxy headers for real client IP
    client_ip = request.headers.get("x-forwarded-for")
    if client_ip:
        client_ip = client_ip.split(",")[0].strip()
    else:
        client_ip = request.client.host if request.client else "127.0.0.1"

    user_agent = request.headers.get("user-agent", "Unknown")
    referrer = request.headers.get("referer")

    # 5. Log click metrics asynchronously
    background_tasks.add_task(
        AnalyticsService.record_click,
        link_id=str(link.id),
        user_agent=user_agent,
        client_ip=client_ip,
        referrer=referrer
    )

    # 6. Perform redirection (302 Found)
    return RedirectResponse(
        url=link.original_url,
        status_code=status.HTTP_302_FOUND
    )
