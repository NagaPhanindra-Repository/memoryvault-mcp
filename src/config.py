"""Configuration management for MemoryVault MCP."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # MCP Server Identity
    MCP_SERVER_NAME: str = "MemoryVault MCP"
    MCP_SERVER_VERSION: str = "1.0.0"

    # Transport configuration
    MCP_TRANSPORT: str = "stdio"  # stdio | http
    MCP_HOST: str = "0.0.0.0"
    MCP_PORT: int = 8000
    PORT: int | None = None  # Render standard injected port
    MCP_HTTP_PATH: str = "/mcp"
    MCP_REQUIRE_AUTH_FOR_HTTP: bool = True
    MCP_API_TOKEN: str = ""

    # Logging
    MCP_LOG_LEVEL: str = "info"
    LOG_FORMAT: str = "json"
    ENABLE_QUERY_LOGGING: bool = False

    # Security
    AUTH_TOKEN_SECRET: str
    TOKEN_EXPIRY_HOURS: int = 24
    ENABLE_AUDIT_LOG: bool = True
    READ_ONLY_MODE: bool = True

    # Performance
    QUERY_TIMEOUT_SECONDS: int = 30
    MAX_SEARCH_RESULTS: int = 100
    CACHE_TTL_SECONDS: int = 300

    # Features
    ENABLE_FUZZY_SEARCH: bool = True
    FUZZY_MATCH_THRESHOLD: int = 80
    ENABLE_BRANCH_MAPPINGS: bool = True

    # Development
    DEBUG: bool = False
    TESTING: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Allow extra env vars not defined in Settings
settings = Settings()
