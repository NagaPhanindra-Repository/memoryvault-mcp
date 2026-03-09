"""Repository for Jira integration data access."""

from typing import Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class JiraRepository:
    """Handles jira_integrations and jira_projects table queries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_integration_by_id(
        self,
        integration_id: str,
        user_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Get Jira integration by ID (user_id kept for compatibility, not filtered)."""
        query = text("""
            SELECT ji.*
            FROM jira_integrations ji
            WHERE ji.id = :integration_id
        """)
        
        result = await self.session.execute(
            query,
            {"integration_id": integration_id}
        )
        row = result.fetchone()
        
        if row:
            data = dict(row._mapping)
            # Never return encrypted token
            if "encrypted_api_token" in data:
                del data["encrypted_api_token"]
            return data
        
        return None
    
    async def get_project_by_id(
        self,
        project_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Get Jira project by ID."""
        query = text("""
            SELECT jp.*
            FROM jira_projects jp
            WHERE jp.id = :project_id
        """)
        
        result = await self.session.execute(query, {"project_id": project_id})
        row = result.fetchone()
        
        return dict(row._mapping) if row else None
