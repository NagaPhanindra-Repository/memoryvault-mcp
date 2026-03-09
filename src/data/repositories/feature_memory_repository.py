"""Repository for feature memory data access."""

from typing import List, Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from fuzzywuzzy import fuzz
from src.config import settings
from src.utils.logger import logger


class FeatureMemoryRepository:
    """Handles feature_memories table queries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def find_by_id(self, feature_memory_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Find feature memory by ID (user_id kept for backward compatibility but not filtered)."""
        query = text("""
            SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
            FROM feature_memories fm
            LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
            LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
            WHERE fm.id = :feature_memory_id
        """)
        
        result = await self.session.execute(
            query,
            {"feature_memory_id": feature_memory_id}
        )
        row = result.fetchone()
        
        return dict(row._mapping) if row else None
    
    async def find_by_story_key(self, story_key: str, user_id: str) -> List[Dict[str, Any]]:
        """Find feature memories by exact Jira story key (searches across all users)."""
        query = text("""
            SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
            FROM feature_memories fm
            LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
            LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
            WHERE fm.jira_story_key = :story_key
            ORDER BY fm.updated_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"story_key": story_key}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def find_by_story_id(self, story_id: str, user_id: str) -> List[Dict[str, Any]]:
        """Find feature memories by exact Jira story ID (searches across all users)."""
        query = text("""
            SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
            FROM feature_memories fm
            LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
            LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
            WHERE fm.jira_story_id = :story_id
            ORDER BY fm.updated_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"story_id": story_id}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def find_by_title_fuzzy(self, title: str, user_id: str) -> List[Dict[str, Any]]:
        """Find feature memories by fuzzy title match (searches across all users)."""
        # First get all candidate records
        query = text("""
            SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
            FROM feature_memories fm
            LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
            LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
            WHERE (fm.title IS NOT NULL OR fm.jira_story_title IS NOT NULL)
            ORDER BY fm.updated_at DESC
            LIMIT 100
        """)
        
        result = await self.session.execute(query, {})
        candidates = [dict(row._mapping) for row in result.fetchall()]
        
        if not settings.ENABLE_FUZZY_SEARCH or not title:
            return candidates
        
        # Calculate fuzzy match scores
        scored_candidates = []
        for candidate in candidates:
            candidate_title = candidate.get("title") or candidate.get("jira_story_title") or ""
            score = fuzz.token_sort_ratio(title.lower(), candidate_title.lower())
            
            if score >= settings.FUZZY_MATCH_THRESHOLD:
                candidate["_match_score"] = score
                scored_candidates.append(candidate)
        
        # Sort by match score descending
        scored_candidates.sort(key=lambda x: x["_match_score"], reverse=True)
        
        logger.debug(
            "Fuzzy search completed",
            query=title,
            candidates=len(candidates),
            matches=len(scored_candidates)
        )
        
        return scored_candidates[:10]  # Return top 10 matches
    
    async def get_all_for_user(self, user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all feature memories (optionally filtered by status)."""
        if status:
            query = text("""
                SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
                FROM feature_memories fm
                LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
                LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
                WHERE fm.status = :status
                ORDER BY fm.updated_at DESC
            """)
            params = {"status": status}
        else:
            query = text("""
                SELECT fm.*, ji.user_id, jp.project_name as jira_project_name, jp.project_key
                FROM feature_memories fm
                LEFT JOIN jira_integrations ji ON fm.jira_integration_id = ji.id
                LEFT JOIN jira_projects jp ON jp.jira_integration_id = ji.id
                ORDER BY fm.updated_at DESC
            """)
            params = {}
        
        result = await self.session.execute(query, params)
        return [dict(row._mapping) for row in result.fetchall()]
