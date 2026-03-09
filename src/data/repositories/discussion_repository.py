"""Repository for discussion data access."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from src.utils.logger import logger


class DiscussionRepository:
    """Handles memory_discussions table queries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_discussions_for_feature(
        self,
        feature_memory_id: str,
        decision_types: Optional[List[str]] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Get discussions for a feature memory with optional filters."""
        
        base_query = """
            SELECT md.*
            FROM memory_discussions md
            WHERE md.feature_memory_id = :feature_memory_id
        """
        
        params: Dict[str, Any] = {"feature_memory_id": feature_memory_id}
        
        if decision_types:
            base_query += " AND md.decision_type = ANY(:decision_types)"
            params["decision_types"] = decision_types
        
        if from_date:
            base_query += " AND md.recorded_at >= :from_date"
            params["from_date"] = from_date
        
        if to_date:
            base_query += " AND md.recorded_at <= :to_date"
            params["to_date"] = to_date
        
        base_query += " ORDER BY md.recorded_at ASC"
        
        query = text(base_query)
        result = await self.session.execute(query, params)
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def search_discussions(
        self,
        user_id: str,
        search_query: str,
        story_key: Optional[str] = None,
        feature_memory_id: Optional[str] = None,
        decision_type: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """Search discussions with multiple filters."""
        
        base_query = """
            SELECT md.*, fm.jira_story_key, fm.title as feature_title
            FROM memory_discussions md
            JOIN feature_memories fm ON md.feature_memory_id = fm.id
            JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
            WHERE ji.user_id = :user_id
        """
        
        params: Dict[str, Any] = {"user_id": user_id, "limit": limit}
        
        # Text search in discussion_text
        if search_query:
            base_query += " AND md.discussion_text ILIKE :search_query"
            params["search_query"] = f"%{search_query}%"
        
        if story_key:
            base_query += " AND fm.jira_story_key = :story_key"
            params["story_key"] = story_key
        
        if feature_memory_id:
            base_query += " AND md.feature_memory_id = :feature_memory_id"
            params["feature_memory_id"] = feature_memory_id
        
        if decision_type:
            base_query += " AND md.decision_type = :decision_type"
            params["decision_type"] = decision_type
        
        if tags:
            # Search for any tag match using array overlap
            base_query += " AND md.tags && :tags"
            params["tags"] = tags
        
        base_query += " ORDER BY md.recorded_at DESC LIMIT :limit"
        
        query = text(base_query)
        result = await self.session.execute(query, params)
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def get_discussions_by_decision_type(
        self,
        feature_memory_id: str,
        decision_type: str,
    ) -> List[Dict[str, Any]]:
        """Get all discussions of a specific decision type."""
        query = text("""
            SELECT md.*
            FROM memory_discussions md
            WHERE md.feature_memory_id = :feature_memory_id
            AND md.decision_type = :decision_type
            ORDER BY md.recorded_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"feature_memory_id": feature_memory_id, "decision_type": decision_type}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def get_latest_changes(
        self,
        feature_memory_id: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Get most recent discussion entries."""
        query = text("""
            SELECT md.*
            FROM memory_discussions md
            WHERE md.feature_memory_id = :feature_memory_id
            ORDER BY md.recorded_at DESC
            LIMIT :limit
        """)
        
        result = await self.session.execute(
            query,
            {"feature_memory_id": feature_memory_id, "limit": limit}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
