"""Repository for git branch mapping data access."""

from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class BranchRepository:
    """Handles git_branch_mappings table queries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_branches_for_feature(
        self,
        feature_memory_id: str,
    ) -> List[Dict[str, Any]]:
        """Get all branch mappings for a feature memory."""
        query = text("""
            SELECT gbm.*
            FROM git_branch_mappings gbm
            WHERE gbm.feature_memory_id = :feature_memory_id
            ORDER BY gbm.created_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"feature_memory_id": feature_memory_id}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
