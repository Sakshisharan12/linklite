import logging
from typing import Optional
import redis.asyncio as aioredis
from app.config.settings import settings

logger = logging.getLogger(__name__)


class RedisManager:
    def __init__(self):
        self.client: Optional[aioredis.Redis] = None

    async def connect(self) -> None:
        """Initializes the Redis connection client and validates connectivity."""
        try:
            if settings.REDIS_URL:
                self.client = aioredis.from_url(
                    settings.REDIS_URL,
                    decode_responses=True,
                    socket_timeout=2.0,
                    socket_connect_timeout=2.0,
                )
            else:
                self.client = aioredis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    password=settings.REDIS_PASSWORD or None,
                    db=settings.REDIS_DB,
                    decode_responses=True,
                    socket_timeout=2.0,            # 2s connection timeout
                    socket_connect_timeout=2.0,    # 2s socket connect timeout
                )
            # Test connectivity
            await self.client.ping()
            logger.info("Successfully connected to Redis.")
        except Exception as e:
            logger.warning(
                f"Redis connection failed: {e}. LinkLite will operate with graceful degradation (db-only)."
            )
            self.client = None

    async def disconnect(self) -> None:
        """Closes the Redis connection client pool safely."""
        if self.client:
            try:
                await self.client.close()
                logger.info("Redis connection closed successfully.")
            except Exception as e:
                logger.error(f"Error closing Redis connection: {e}")
            finally:
                self.client = None

    async def get_client(self) -> Optional[aioredis.Redis]:
        """Exposes the internal Redis connection client if active."""
        if self.client:
            return self.client
        return None


# Global Redis manager instance
redis_manager = RedisManager()
