"""Repository for attachment data access."""

from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class AttachmentRepository:
    """Handles memory_attachments table queries."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_attachments_for_feature(
        self,
        feature_memory_id: str,
    ) -> List[Dict[str, Any]]:
        """Get all attachments for a feature memory."""
        query = text("""
            SELECT ma.*
            FROM memory_attachments ma
            WHERE ma.feature_memory_id = :feature_memory_id
            AND ma.discussion_id IS NULL
            ORDER BY ma.uploaded_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"feature_memory_id": feature_memory_id}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
    
    async def get_attachments_for_discussion(
        self,
        discussion_id: str,
    ) -> List[Dict[str, Any]]:
        """Get all attachments for a specific discussion."""
        query = text("""
            SELECT ma.*
            FROM memory_attachments ma
            WHERE ma.discussion_id = :discussion_id
            ORDER BY ma.uploaded_at DESC
        """)
        
        result = await self.session.execute(
            query,
            {"discussion_id": discussion_id}
        )
        
        return [dict(row._mapping) for row in result.fetchall()]
