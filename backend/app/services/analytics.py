import logging
from typing import Optional
from app.database.session import AsyncSessionLocal
from app.models.analytics import Click
from app.utils.ua import parse_user_agent
from app.utils.geo import get_country_from_ip

logger = logging.getLogger(__name__)


class AnalyticsService:
    @staticmethod
    async def record_click(
        link_id: str,
        user_agent: str,
        client_ip: str,
        referrer: Optional[str]
    ) -> None:
        """Asynchronously records click metrics in an isolated database session.

        This ensures the query does not depend on the active request session pool.
        """
        try:
            # 1. Parse client details asynchronously
            ua_info = parse_user_agent(user_agent)
            country = await get_country_from_ip(client_ip)

            import uuid
            if isinstance(link_id, str):
                try:
                    link_id = uuid.UUID(link_id)
                except ValueError:
                    pass

            # 2. Open a dedicated database session for the background write
            async with AsyncSessionLocal() as db:
                click_log = Click(
                    link_id=link_id,
                    browser=ua_info["browser"],
                    os=ua_info["os"],
                    device=ua_info["device"],
                    country=country,
                    referrer=referrer,
                )
                db.add(click_log)
                await db.commit()
                
            logger.info(f"Successfully recorded click for Link {link_id}")
        except Exception as e:
            logger.error(f"Failed to record analytics click: {e}", exc_info=True)
