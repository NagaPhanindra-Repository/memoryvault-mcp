"""Health check tool for monitoring server status."""

from typing import Dict, Any
from src.schemas.context_schemas import HealthCheckResult
from src.utils.db_connection import db_connection
from src.utils.logger import logger
from src.utils.time_utils import now_utc, format_iso_date
from src.config import settings


async def health_check() -> Dict[str, Any]:
    """
    Perform health check on the MCP server.
    
    Returns:
    - status: overall health status
    - database: database connection status
    - timestamp: current server time
    - version: server version
    - readOnly: whether server is in read-only mode
    """
    try:
        logger.info("Performing health check")
        
        # Check database connection
        db_healthy = await db_connection.health_check()
        db_status = "connected" if db_healthy else "disconnected"
        
        # Determine overall status
        overall_status = "healthy" if db_healthy else "unhealthy"
        
        result = HealthCheckResult(
            status=overall_status,
            database=db_status,
            timestamp=format_iso_date(now_utc()),
            version=settings.MCP_SERVER_VERSION,
            readOnly=settings.READ_ONLY_MODE,
        )
        
        logger.info(
            "Health check completed",
            status=overall_status,
            database=db_status,
        )
        
        return result.model_dump()
    
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        
        return HealthCheckResult(
            status="error",
            database="unknown",
            timestamp=format_iso_date(now_utc()),
            version=settings.MCP_SERVER_VERSION,
            readOnly=settings.READ_ONLY_MODE,
        ).model_dump()
