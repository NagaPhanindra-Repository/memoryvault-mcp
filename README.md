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

## Live Instance

**Production Server:** https://memoryvault-mcp.onrender.com/mcp

Contact the administrator for access token.

## Prerequisites

**Required:** TrueMem AI application with populated data
1. Jira integrations configured
2. Feature memories created for stories
3. Discussion notes added (requirements, edge-cases, changes, etc.)
4. PostgreSQL database with TrueMem schema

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

### Remote (Production)

Connect to the live production server:

```json
{
  "mcp.servers": {
    "memoryvault": {
      "transport": "http",
      "url": "https://memoryvault-mcp.onrender.com/mcp",
      "headers": {
        "Authorization": "Bearer <your-token-here>"
      }
    }
  }
}
```

Contact administrator for access token.

## Usage Example

In Copilot Chat:
```
@memoryvault What's the context for SCRUM-6?
@memoryvault Show me all edge cases for user authentication
@memoryvault What branches are related to the login feature?
```

## Security Notes

- Always use `READ_ONLY_MODE=true` in production
- Enable HTTP authentication for cloud deployments
- Use strong random tokens (32+ characters)
- Restrict database user to minimum required permissions
- Never commit `.env` file to git

## Contributing

Pull requests welcome. For major changes, open an issue first.

## License

Naga Phanindra ravuri

