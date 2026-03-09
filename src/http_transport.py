"""HTTP transport runtime for MemoryVault MCP."""

import anyio
import uvicorn
from starlette.applications import Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

from mcp.server.streamable_http import StreamableHTTPServerTransport

from src.config import settings
from src.server import initialize_server, mcp_server, shutdown_server
from src.utils.logger import logger


class HttpAuthMiddleware(BaseHTTPMiddleware):
    """Protect MCP HTTP endpoint with bearer token when enabled."""

    async def dispatch(self, request: Request, call_next):
        if not settings.MCP_REQUIRE_AUTH_FOR_HTTP:
            return await call_next(request)

        if not request.url.path.startswith(settings.MCP_HTTP_PATH):
            return await call_next(request)

        if not settings.MCP_API_TOKEN:
            logger.error("MCP_REQUIRE_AUTH_FOR_HTTP is enabled but MCP_API_TOKEN is empty")
            return JSONResponse({"error": "Server auth misconfiguration"}, status_code=500)

        auth_header = request.headers.get("authorization", "")
        expected = f"Bearer {settings.MCP_API_TOKEN}"
        if auth_header != expected:
            logger.warning("Unauthorized MCP HTTP request", path=request.url.path)
            return JSONResponse({"error": "Unauthorized"}, status_code=401)

        return await call_next(request)


async def run_http_server() -> None:
    """Start MCP server over streamable HTTP transport."""
    http_port = settings.PORT or settings.MCP_PORT
    transport = StreamableHTTPServerTransport(
        mcp_session_id=None,
        is_json_response_enabled=True,
    )

    async def healthz(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok", "service": settings.MCP_SERVER_NAME})

    async def app_lifespan(_app: Starlette):
        await initialize_server()
        async with anyio.create_task_group() as tg:
            async with transport.connect() as (read_stream, write_stream):
                tg.start_soon(
                    mcp_server.run,
                    read_stream,
                    write_stream,
                    mcp_server.create_initialization_options(),
                )
                logger.info(
                    "Starting MCP HTTP transport",
                    host=settings.MCP_HOST,
                    port=http_port,
                    path=settings.MCP_HTTP_PATH,
                )
                yield
                await shutdown_server()
                await transport.terminate()
                tg.cancel_scope.cancel()

    app = Starlette(
        lifespan=app_lifespan,
        routes=[
            Route("/healthz", healthz, methods=["GET"]),
            Mount(settings.MCP_HTTP_PATH, app=transport.handle_request),
        ],
    )
    app.add_middleware(HttpAuthMiddleware)

    server = uvicorn.Server(
        config=uvicorn.Config(
            app=app,
            host=settings.MCP_HOST,
            port=http_port,
            log_level=settings.MCP_LOG_LEVEL.lower(),
        )
    )

    await server.serve()
