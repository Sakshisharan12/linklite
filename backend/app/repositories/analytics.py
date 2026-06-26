from datetime import datetime, timezone
from typing import Any, Dict, List
from sqlalchemy import and_, func, select, Date
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analytics import Click
from app.repositories.base import CRUDBase


class CRUDAnalytics(CRUDBase[Click, Any, Any]):
    async def get_total_clicks(self, db: AsyncSession, link_id: str) -> int:
        """Fetch total redirect click count for a given link."""
        import uuid
        if isinstance(link_id, str):
            try:
                link_id = uuid.UUID(link_id)
            except ValueError:
                pass
        query = select(func.count()).select_from(self.model).where(self.model.link_id == link_id)
        result = await db.execute(query)
        return result.scalar() or 0

    async def get_clicks_over_time(
        self, db: AsyncSession, link_id: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """Fetch click count aggregated daily over a given number of days."""
        import uuid
        if isinstance(link_id, str):
            try:
                link_id = uuid.UUID(link_id)
            except ValueError:
                pass
        # For Postgres, date_trunc or casting to DATE extracts the day part
        # Group clicks by day
        query = (
            select(
                func.cast(self.model.timestamp, Date).label("click_date"),
                func.count().label("count")
            )
            .where(self.model.link_id == link_id)
            .group_by("click_date")
            .order_by("click_date")
        )
        result = await db.execute(query)
        return [
            {"date": row.click_date.isoformat(), "clicks": row.count}
            for row in result.all()
        ]

    async def get_dimension_breakdown(
        self, db: AsyncSession, link_id: str, dimension_name: str, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Generic aggregation query to count clicks across a specific dimension (e.g.

        os, browser, country, device, referrer).
        """
        import uuid
        if isinstance(link_id, str):
            try:
                link_id = uuid.UUID(link_id)
            except ValueError:
                pass
        column = getattr(self.model, dimension_name, None)
        if column is None:
            raise ValueError(f"Invalid dimension: {dimension_name}")
            
        query = (
            select(column.label("name"), func.count().label("count"))
            .where(self.model.link_id == link_id)
            .group_by(column)
            .order_by(func.count().desc())
            .limit(limit)
        )
        result = await db.execute(query)
        return [
            {"name": row.name or "Direct / Unknown", "value": row.count}
            for row in result.all()
        ]


analytics_repo = CRUDAnalytics(Click)
