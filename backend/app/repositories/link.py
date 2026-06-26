from typing import List, Optional
from sqlalchemy import and_, or_, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.link import Link
from app.repositories.base import CRUDBase
from app.schemas.link import LinkCreate, LinkUpdate


class CRUDLink(CRUDBase[Link, LinkCreate, LinkUpdate]):
    async def get_by_short_code(self, db: AsyncSession, short_code: str) -> Optional[Link]:
        """Fetch active link by short code."""
        query = select(self.model).where(self.model.short_code == short_code)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_custom_alias(self, db: AsyncSession, custom_alias: str) -> Optional[Link]:
        """Fetch active link by custom alias."""
        query = select(self.model).where(self.model.custom_alias == custom_alias)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_code_or_alias(self, db: AsyncSession, identifier: str) -> Optional[Link]:
        """Fetch link that matches either short_code OR custom_alias."""
        query = select(self.model).where(
            or_(
                self.model.short_code == identifier,
                self.model.custom_alias == identifier
            )
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_user_links(
        self, db: AsyncSession, user_id: str, *, skip: int = 0, limit: int = 100
    ) -> List[Link]:
        """Fetch paginated links created by a specific user."""
        import uuid
        if isinstance(user_id, str):
            try:
                user_id = uuid.UUID(user_id)
            except ValueError:
                pass
        query = (
            select(self.model)
            .where(self.model.user_id == user_id)
            .order_by(self.model.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    async def get_user_links_count(self, db: AsyncSession, user_id: str) -> int:
        """Get total count of links created by a user."""
        import uuid
        if isinstance(user_id, str):
            try:
                user_id = uuid.UUID(user_id)
            except ValueError:
                pass
        query = select(func.count()).select_from(self.model).where(self.model.user_id == user_id)
        result = await db.execute(query)
        return result.scalar() or 0

    async def search_user_links(
        self,
        db: AsyncSession,
        user_id: str,
        *,
        search_query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Link]:
        """Search links belonging to a user by matching original_url, short_code, or alias."""
        import uuid
        if isinstance(user_id, str):
            try:
                user_id = uuid.UUID(user_id)
            except ValueError:
                pass
        term = f"%{search_query}%"
        query = (
            select(self.model)
            .where(
                and_(
                    self.model.user_id == user_id,
                    or_(
                        self.model.original_url.ilike(term),
                        self.model.short_code.ilike(term),
                        self.model.custom_alias.ilike(term),
                    ),
                )
            )
            .order_by(self.model.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    async def search_user_links_count(self, db: AsyncSession, user_id: str, *, search_query: str) -> int:
        """Get count of searched links belonging to a user."""
        import uuid
        if isinstance(user_id, str):
            try:
                user_id = uuid.UUID(user_id)
            except ValueError:
                pass
        term = f"%{search_query}%"
        query = (
            select(func.count())
            .select_from(self.model)
            .where(
                and_(
                    self.model.user_id == user_id,
                    or_(
                        self.model.original_url.ilike(term),
                        self.model.short_code.ilike(term),
                        self.model.custom_alias.ilike(term),
                    ),
                )
            )
        )
        result = await db.execute(query)
        return result.scalar() or 0


link_repo = CRUDLink(Link)
