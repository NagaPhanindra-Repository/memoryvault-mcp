"""MemoryVault MCP - Main entry point."""

import asyncio
import signal
import sys

from src.config import settings
from src.http_transport import run_http_server
from src.server import initialize_server, mcp_server, shutdown_server
from src.utils.logger import logger


async def run_stdio_server() -> None:
    """Run MCP server over stdio transport for local IDE clients."""
    await initialize_server()

    def signal_handler(sig, _frame):
        logger.info("Received shutdown signal", signal=sig)
        asyncio.create_task(shutdown_server())
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    logger.info(
        "Starting MemoryVault MCP server",
        server_name=settings.MCP_SERVER_NAME,
        version=settings.MCP_SERVER_VERSION,
        transport="stdio",
    )

    from mcp.server.stdio import stdio_server

    logger.info("MCP server waiting for client connections over stdio")
    async with stdio_server() as (read_stream, write_stream):
        logger.info("MCP stdio transport established")
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options(),
        )


async def main() -> None:
    """Start the configured MCP transport mode."""
    transport = settings.MCP_TRANSPORT.lower().strip()
    if transport == "stdio":
        await run_stdio_server()
        return

    if transport == "http":
        await run_http_server()
        return

    raise ValueError(f"Unsupported MCP_TRANSPORT: {settings.MCP_TRANSPORT}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error("Server crashed", error=str(e))
        sys.exit(1)
