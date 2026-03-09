"""Logging utilities for MemoryVault MCP."""

import logging
import sys
import structlog
from src.config import settings


def configure_logging():
    """Configure structured logging for the application."""
    level_name = settings.MCP_LOG_LEVEL.upper()
    level = getattr(logging, level_name, logging.INFO)

    if not isinstance(level, int):
        level = logging.INFO
        level_name = "INFO"

    # Ensure stdlib logging is configured so INFO logs are emitted.
    logging.basicConfig(
        level=level,
        stream=sys.stderr,
        format="%(message)s",
        force=True,
    )
    
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if settings.LOG_FORMAT == "json":
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer())
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    if settings.MCP_LOG_LEVEL.upper() != level_name:
        logging.getLogger(__name__).warning(
            "Invalid MCP_LOG_LEVEL; falling back to INFO",
            extra={"configured_level": settings.MCP_LOG_LEVEL},
        )


# Initialize logging
configure_logging()
logger = structlog.get_logger()
