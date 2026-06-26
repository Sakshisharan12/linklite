from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.database.redis import redis_manager

router = APIRouter()


@router.get("", status_code=status.HTTP_200_OK)
async def health_check(db: AsyncSession = Depends(get_db)) -> dict:
    """Readiness and liveliness probe that verifies database and cache connections."""
    health_status = {
        "status": "healthy",
        "database": "unhealthy",
        "redis": "unhealthy"
    }
    
    # 1. Verify PostgreSQL connection
    try:
        await db.execute(text("SELECT 1"))
        health_status["database"] = "healthy"
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["database"] = f"unhealthy: {str(e)}"
        
    # 2. Verify Redis connection
    try:
        redis = await redis_manager.get_client()
        if redis:
            await redis.ping()
            health_status["redis"] = "healthy"
        else:
            health_status["status"] = "degraded"
            health_status["redis"] = "offline (degraded)"
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["redis"] = f"unhealthy: {str(e)}"
        
    return health_status
