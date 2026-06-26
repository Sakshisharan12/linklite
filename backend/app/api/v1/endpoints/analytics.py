from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.repositories.link import link_repo
from app.repositories.analytics import analytics_repo
from app.schemas.analytics import LinkAnalyticsResponse
from app.services.auth import get_current_user

router = APIRouter()


@router.get("/{link_id}", response_model=LinkAnalyticsResponse)
async def get_link_analytics(
    *,
    db: AsyncSession = Depends(get_db),
    link_id: str,
    days: int = Query(30, ge=1, le=90),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Fetch aggregated click analytics data for a specific short link."""
    # 1. Verify link exists
    link = await link_repo.get(db, id=link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link not found."
        )
        
    # 2. Enforce ownership access rules
    if str(link.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to analytics for this link."
        )

    # 3. Retrieve aggregates concurrently/sequentially
    total_clicks = await analytics_repo.get_total_clicks(db, link_id=link_id)
    clicks_over_time = await analytics_repo.get_clicks_over_time(db, link_id=link_id, days=days)
    
    browsers = await analytics_repo.get_dimension_breakdown(db, link_id=link_id, dimension_name="browser")
    os_list = await analytics_repo.get_dimension_breakdown(db, link_id=link_id, dimension_name="os")
    devices = await analytics_repo.get_dimension_breakdown(db, link_id=link_id, dimension_name="device")
    countries = await analytics_repo.get_dimension_breakdown(db, link_id=link_id, dimension_name="country")
    referrers = await analytics_repo.get_dimension_breakdown(db, link_id=link_id, dimension_name="referrer")

    return LinkAnalyticsResponse(
        total_clicks=total_clicks,
        clicks_over_time=clicks_over_time,
        browsers=browsers,
        os=os_list,
        devices=devices,
        countries=countries,
        referrers=referrers
    )
