import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional, Union
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.redis import redis_manager
from app.models.link import Link
from app.repositories.link import link_repo
from app.schemas.link import LinkCreate
from app.services.auth import get_password_hash, verify_password
from app.utils.codec import generate_random_code

logger = logging.getLogger(__name__)


class LinkService:
    @staticmethod
    async def create_link(db: AsyncSession, link_in: LinkCreate, user_id: Optional[str] = None) -> Link:
        """Creates a new short link, validates aliases, hashes optional passwords, and updates cache."""
        # 1. Handle Custom Alias
        if link_in.custom_alias:
            # Check for alias availability in DB
            existing_alias = await link_repo.get_by_custom_alias(db, link_in.custom_alias)
            if existing_alias:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This custom alias is already in use."
                )
            short_code = link_in.custom_alias
        else:
            # 2. Generate random short code with collision check retries
            short_code = None
            for _ in range(3):
                candidate = generate_random_code(7)
                existing = await link_repo.get_by_short_code(db, candidate)
                if not existing:
                    short_code = candidate
                    break
            if not short_code:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate a unique short link. Please try again."
                )

        # 3. Hash optional password
        password_hash = None
        if link_in.password:
            password_hash = get_password_hash(link_in.password)

        # 4. Save to Database
        owner_id = uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        new_link = Link(
            user_id=owner_id,
            original_url=link_in.original_url,
            short_code=short_code if not link_in.custom_alias else generate_random_code(7),
            custom_alias=link_in.custom_alias,
            password_hash=password_hash,
            expires_at=link_in.expires_at,
            is_active=True
        )
        # Note: If custom alias was provided, we generate a fallback short_code anyway
        # but the primary redirection index is alias. Let's make sure the short_code field is unique.
        if link_in.custom_alias:
            # If custom alias is provided, the short_code itself is just a fallback random code
            # to respect database unique constraints on short_code.
            pass
        else:
            new_link.short_code = short_code

        db.add(new_link)
        await db.commit()
        await db.refresh(new_link)

        # 5. Populate Cache asynchronously (if Redis is active)
        await LinkService._cache_link(new_link)

        return new_link

    @staticmethod
    async def resolve_link(db: AsyncSession, identifier: str) -> Optional[Link]:
        """Resolves a short code or custom alias to a Link object using the Cache-Aside pattern."""
        # 1. Try fetching from Redis Cache
        cached_link = await LinkService._get_cached_link(identifier)
        if cached_link:
            return cached_link

        # 2. Cache Miss: Query SQL Database
        link = await link_repo.get_by_code_or_alias(db, identifier)
        if not link:
            return None

        # 3. Cache the retrieved Link details
        await LinkService._cache_link(link)
        return link

    @staticmethod
    async def verify_link_password(link: Link, password: str) -> bool:
        """Verifies if the submitted password matches the link hash."""
        if not link.password_hash:
            return True
        return verify_password(password, link.password_hash)

    @staticmethod
    async def _cache_link(link: Link) -> None:
        """Helper to store link metadata in Redis."""
        redis = await redis_manager.get_client()
        if not redis:
            return

        cache_key = f"link:{link.short_code}"
        # We also cache the alias mapping to the short code key to prevent double storage
        alias_key = f"alias:{link.custom_alias}" if link.custom_alias else None

        # Determine TTL
        ttl = 86400  # Default to 24 hours
        if link.expires_at:
            now_utc = datetime.now(timezone.utc)
            # Ensure timezone-aware datetime comparison
            expires_at_utc = link.expires_at
            if expires_at_utc.tzinfo is None:
                expires_at_utc = expires_at_utc.replace(tzinfo=timezone.utc)
            delta = int((expires_at_utc - now_utc).total_seconds())
            if delta <= 0:
                # Already expired, don't cache
                return
            ttl = min(delta, ttl)

        payload = {
            "id": str(link.id),
            "original_url": link.original_url,
            "short_code": link.short_code,
            "custom_alias": link.custom_alias or "",
            "password_hash": link.password_hash or "",
            "expires_at": link.expires_at.isoformat() if link.expires_at else "",
            "is_active": "1" if link.is_active else "0"
        }

        try:
            # Set link mapping details
            await redis.set(cache_key, json.dumps(payload), ex=ttl)
            if alias_key:
                # Cache custom alias pointing to the short_code cache key
                await redis.set(alias_key, link.short_code, ex=ttl)
        except Exception as e:
            logger.warning(f"Error caching link {link.short_code} in Redis: {e}")

    @staticmethod
    async def _get_cached_link(identifier: str) -> Optional[Link]:
        """Helper to retrieve cached link metadata from Redis."""
        redis = await redis_manager.get_client()
        if not redis:
            return None

        try:
            # Resolve custom alias mapping if it exists
            alias_key = f"alias:{identifier}"
            short_code = await redis.get(alias_key)
            
            # If no alias mapping, assume identifier is the short_code itself
            target_code = short_code if short_code else identifier
            cache_key = f"link:{target_code}"
            
            data_str = await redis.get(cache_key)
            if not data_str:
                return None

            data = json.loads(data_str)
            # Reconstruct Link model shell
            link = Link(
                id=uuid.UUID(data["id"]),
                original_url=data["original_url"],
                short_code=data["short_code"],
                custom_alias=data["custom_alias"] if data["custom_alias"] != "" else None,
                password_hash=data["password_hash"] if data["password_hash"] != "" else None,
                expires_at=datetime.fromisoformat(data["expires_at"]) if data["expires_at"] != "" else None,
                is_active=data["is_active"] == "1"
            )
            return link
        except Exception as e:
            logger.warning(f"Error reading cached link {identifier}: {e}")
            return None

    @staticmethod
    async def invalidate_cache(short_code: str, custom_alias: Optional[str] = None) -> None:
        """Removes a link key and its custom alias mapping from Redis."""
        redis = await redis_manager.get_client()
        if not redis:
            return
        try:
            await redis.delete(f"link:{short_code}")
            if custom_alias:
                await redis.delete(f"alias:{custom_alias}")
        except Exception as e:
            logger.warning(f"Error invalidating cache for short code {short_code}: {e}")
