"""MemoryVault MCP Server - Main server setup and tool registration."""

import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent

from src.config import settings
from src.utils.logger import logger
from src.utils.db_connection import db_connection
from src.data.repositories import (
    FeatureMemoryRepository,
    DiscussionRepository,
    JiraRepository,
    AttachmentRepository,
    BranchRepository,
)
from src.schemas.tool_schemas import (
    ResolveFeatureMemoryInput,
    GetFeatureMemoryContextInput,
    GetDiscussionTimelineInput,
    SearchDiscussionsInput,
    GetChangeGuidanceInput,
    ListRelatedBranchesInput,
)
from src.tools import (
    resolve_feature_memory,
    get_feature_memory_context,
    get_discussion_timeline,
    search_discussions,
    get_change_guidance,
    list_related_branches,
    health_check,
)


# Create MCP server instance
mcp_server = Server(settings.MCP_SERVER_NAME)


def create_tool_definitions():
    """Define all MCP tools with their schemas."""
    
    tools = [
        Tool(
            name="resolve_feature_memory",
            description=(
                "Resolve feature memory by Jira story key, ID, or name. "
                "Priority: exact story key → story ID → feature ID → fuzzy title match. "
                "Returns matching feature memories with confidence scores."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "storyKey": {"type": "string", "description": "Jira story key (e.g., PROJ-123)"},
                    "storyId": {"type": "string", "description": "Jira story ID"},
                    "storyName": {"type": "string", "description": "Jira story title"},
                    "featureName": {"type": "string", "description": "Feature memory title"},
                    "featureId": {"type": "string", "description": "Feature memory UUID"},
                    "userId": {"type": "string", "description": "User ID for scoping"},
                },
                "required": ["userId"],
            },
        ),
        Tool(
            name="get_feature_memory_context",
            description=(
                "Get complete context packet for a feature memory including discussions, "
                "attachments, branches, and Jira info. Returns normalized JSON for AI agents."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "featureMemoryId": {"type": "string", "description": "Feature memory UUID"},
                    "includeDiscussions": {"type": "boolean", "description": "Include discussion timeline", "default": True},
                    "includeAttachments": {"type": "boolean", "description": "Include attachments", "default": True},
                    "includeBranches": {"type": "boolean", "description": "Include git branches", "default": True},
                    "userId": {"type": "string", "description": "User ID for access control"},
                },
                "required": ["featureMemoryId", "userId"],
            },
        ),
        Tool(
            name="get_discussion_timeline",
            description=(
                "Get chronological timeline of discussions with optional filters by decision type "
                "(requirement, edge-case, change, conflict, clarification) and date range."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "featureMemoryId": {"type": "string", "description": "Feature memory UUID"},
                    "decisionTypes": {"type": "array", "items": {"type": "string"}, "description": "Filter by decision types"},
                    "fromDate": {"type": "string", "description": "Start date (ISO format)"},
                    "toDate": {"type": "string", "description": "End date (ISO format)"},
                    "userId": {"type": "string", "description": "User ID for access control"},
                },
                "required": ["featureMemoryId", "userId"],
            },
        ),
        Tool(
            name="search_discussions",
            description=(
                "Search discussions across feature memories with text query and filters "
                "(story key, decision type, tags). Returns relevant discussion snippets."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query string"},
                    "storyKey": {"type": "string", "description": "Filter by Jira story key"},
                    "featureMemoryId": {"type": "string", "description": "Filter by feature memory"},
                    "decisionType": {"type": "string", "description": "Filter by decision type"},
                    "tags": {"type": "array", "items": {"type": "string"}, "description": "Filter by tags"},
                    "limit": {"type": "integer", "description": "Max results", "default": 50},
                    "userId": {"type": "string", "description": "User ID for scoping"},
                },
                "required": ["query", "userId"],
            },
        ),
        Tool(
            name="get_change_guidance",
            description=(
                "Get implementation-ready guidance extracted from discussions: requirements, "
                "edge cases, changes, conflicts, clarifications, and unresolved items."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "featureMemoryId": {"type": "string", "description": "Feature memory UUID"},
                    "userId": {"type": "string", "description": "User ID for access control"},
                },
                "required": ["featureMemoryId", "userId"],
            },
        ),
        Tool(
            name="list_related_branches",
            description=(
                "List git branches related to a feature memory with repository information."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "featureMemoryId": {"type": "string", "description": "Feature memory UUID"},
                    "userId": {"type": "string", "description": "User ID for access control"},
                },
                "required": ["featureMemoryId", "userId"],
            },
        ),
        Tool(
            name="health_check",
            description=(
                "Check MCP server health including database connection, version, and settings."
            ),
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]
    
    return tools


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools."""
    logger.debug("Listing available tools")
    return create_tool_definitions()


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool invocation."""
    
    logger.info("Tool invoked", tool_name=name, arguments=arguments)
    
    try:
        async with db_connection.get_session() as session:
            # Create repository instances
            feature_repo = FeatureMemoryRepository(session)
            discussion_repo = DiscussionRepository(session)
            jira_repo = JiraRepository(session)
            attachment_repo = AttachmentRepository(session)
            branch_repo = BranchRepository(session)
            
            result = None
            
            # Route to appropriate tool handler
            if name == "resolve_feature_memory":
                input_data = ResolveFeatureMemoryInput(**arguments)
                result = await resolve_feature_memory(input_data, feature_repo)
            
            elif name == "get_feature_memory_context":
                input_data = GetFeatureMemoryContextInput(**arguments)
                result = await get_feature_memory_context(
                    input_data, feature_repo, discussion_repo, 
                    jira_repo, attachment_repo, branch_repo
                )
            
            elif name == "get_discussion_timeline":
                input_data = GetDiscussionTimelineInput(**arguments)
                result = await get_discussion_timeline(
                    input_data, feature_repo, discussion_repo
                )
            
            elif name == "search_discussions":
                input_data = SearchDiscussionsInput(**arguments)
                result = await search_discussions(input_data, discussion_repo)
            
            elif name == "get_change_guidance":
                input_data = GetChangeGuidanceInput(**arguments)
                result = await get_change_guidance(
                    input_data, feature_repo, discussion_repo
                )
            
            elif name == "list_related_branches":
                input_data = ListRelatedBranchesInput(**arguments)
                result = await list_related_branches(
                    input_data, feature_repo, branch_repo
                )
            
            elif name == "health_check":
                result = await health_check()
            
            else:
                raise ValueError(f"Unknown tool: {name}")

            logger.info("Tool completed", tool_name=name)
            
            # Return result as JSON text content
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    except Exception as e:
        error_msg = f"Tool execution failed: {str(e)}"
        logger.error("Tool execution error", tool_name=name, error=str(e))
        return [TextContent(type="text", text=json.dumps({"error": error_msg}, indent=2))]


async def initialize_server():
    """Initialize the MCP server and database connection."""
    logger.info(
        "Initializing MemoryVault MCP",
        version=settings.MCP_SERVER_VERSION,
        read_only=settings.READ_ONLY_MODE,
    )
    
    # Initialize database connection
    await db_connection.initialize()
    
    logger.info("MemoryVault MCP initialized successfully")


async def shutdown_server():
    """Cleanup and shutdown the server."""
    logger.info("Shutting down MemoryVault MCP")
    
    # Close database connections
    await db_connection.close()
    
    logger.info("MemoryVault MCP shutdown complete")
