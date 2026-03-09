# Production Docker image for MemoryVault MCP (Render-ready)

FROM python:3.11-slim

WORKDIR /app

# System dependencies required by asyncpg build/runtime on slim images.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV MCP_TRANSPORT=http
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8000
ENV MCP_HTTP_PATH=/mcp

# Run as non-root user in production.
RUN useradd --create-home --shell /usr/sbin/nologin appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Health endpoint used by Render and container platforms.
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:' + __import__('os').environ.get('MCP_PORT', '8000') + '/healthz').read()" || exit 1

# Render injects PORT; map it to MCP_PORT before boot.
CMD ["sh", "-c", "if [ -n \"$PORT\" ]; then export MCP_PORT=$PORT; fi; python -m src.main"]
