# MemoryVault MCP

MCP server that provides coding agents with complete implementation context from TrueMem AI, reducing requirement misses and accelerating feature delivery.

## Overview

MemoryVault MCP connects AI coding assistants (GitHub Copilot, Claude, etc.) to your team's feature memory stored in TrueMem AI. Developers get instant access to Jira story details, requirements discussions, edge cases, and implementation decisions—all through natural language queries.

**Available Tools:**
- `resolve_feature_memory` - Find feature by Jira key/ID/name
- `get_feature_memory_context` - Get complete context with discussions
- `get_discussion_timeline` - View chronological decision history
- `search_discussions` - Search across all memory discussions
- `get_change_guidance` - Extract implementation guidance
- `list_related_branches` - Find related git branches
- `health_check` - Server health status

## Prerequisites

**Required:** TrueMem AI application with populated data
1. Jira integrations configured
2. Feature memories created for stories
3. Discussion notes added (requirements, edge-cases, changes, etc.)
4. PostgreSQL database with TrueMem schema

## Architecture

**Data Source:** PostgreSQL database from TrueMem AI  
**Runtime:** Python 3.11+ with MCP SDK  
**Transport Modes:**
- **stdio** - Local IDE integration (process launch)
- **http** - Cloud deployment (REST API)

## Configuration

### Transport Mode Selection

Set `MCP_TRANSPORT` environment variable:
- `stdio` - For local Copilot/IDE usage
- `http` - For cloud-hosted deployment (Render, AWS, etc.)

### HTTP Mode Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `MCP_HOST` | `0.0.0.0` | Bind address |
| `MCP_PORT` | `8000` | Server port (Render uses `$PORT`) |
| `MCP_HTTP_PATH` | `/mcp` | MCP endpoint path |
| `MCP_REQUIRE_AUTH_FOR_HTTP` | `true` | Enable bearer token auth |
| `MCP_API_TOKEN` | - | Authentication token (required if auth enabled) |

## Quick Start

### Local Development (stdio)

```bash
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your DATABASE_URL
export MCP_TRANSPORT=stdio  # Windows: set MCP_TRANSPORT=stdio
python -m src.main
```

### Cloud Deployment (http)

See [README_RENDER_DOCKER.md](README_RENDER_DOCKER.md) for detailed Render deployment guide.

**Minimum environment variables:**
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
AUTH_TOKEN_SECRET=<random-secret>
MCP_TRANSPORT=http
MCP_REQUIRE_AUTH_FOR_HTTP=true
MCP_API_TOKEN=<random-token>
READ_ONLY_MODE=true
```

**Endpoints:**
- Health: `GET /healthz`
- MCP: `POST /mcp` (with `Authorization: Bearer <token>` header)

## GitHub Copilot Integration

### Local (stdio)

Add to `.vscode/settings.json`:

```json
{
  "mcp.servers": {
    "memoryvault": {
      "command": "/path/to/venv/bin/python",
      "args": ["-m", "src.main"],
      "cwd": "/path/to/memoryvault-mcp",
      "env": {
        "MCP_TRANSPORT": "stdio",
        "DATABASE_URL": "postgresql+asyncpg://user:pass@host/db"
      }
    }
  }
}
```

### Remote (http)

```json
{
  "mcp.servers": {
    "memoryvault": {
      "transport": "http",
      "url": "https://your-service.onrender.com/mcp",
      "headers": {
        "Authorization": "Bearer your-token-here"
      }
    }
  }
}
```

## Usage Example

In Copilot Chat:
```
@memoryvault What's the context for SCRUM-6?
@memoryvault Show me all edge cases for user authentication
@memoryvault What branches are related to the login feature?
```

## Environment Variables

**Required:**
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
AUTH_TOKEN_SECRET=<random-secret>
MCP_TRANSPORT=http
MCP_REQUIRE_AUTH_FOR_HTTP=true
MCP_API_TOKEN=<random-token>
READ_ONLY_MODE=true
```

See `.env.example` for complete configuration options.

## Security Notes

- Always use `READ_ONLY_MODE=true` in production
- Enable HTTP authentication for cloud deployments
- Use strong random tokens (32+ characters)
- Restrict database user to minimum required permissions
- Never commit `.env` file to git

## Contributing

Pull requests welcome. For major changes, open an issue first.

## License

MIT


