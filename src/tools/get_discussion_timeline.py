"""Get chronological timeline of discussions with decision type filtering."""

from typing import Dict, Any, List
from src.schemas.tool_schemas import GetDiscussionTimelineInput
from src.data.repositories import DiscussionRepository, FeatureMemoryRepository
from src.data.mappers import ContextMapper
from src.auth import access_control, audit_logger
from src.utils.logger import logger
from src.utils.time_utils import parse_iso_date


async def get_discussion_timeline(
    input_data: GetDiscussionTimelineInput,
    feature_repo: FeatureMemoryRepository,
    discussion_repo: DiscussionRepository,
) -> Dict[str, Any]:
    """
    Get chronological discussion timeline with optional filters.
    
    Returns timeline grouped by date and decision type:
    - requirement
    - edge-case
    - change
    - conflict
    - clarification
    """
    try:
        # Access control
        await access_control.check_user_access(input_data.userId, input_data.featureMemoryId)
        
        logger.info(
            "Fetching discussion timeline",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            decision_types=input_data.decisionTypes,
        )
        
        # Verify feature memory exists and user has access
        feature_memory = await feature_repo.find_by_id(
            input_data.featureMemoryId,
            input_data.userId
        )
        
        if not feature_memory:
            raise ValueError(f"Feature memory {input_data.featureMemoryId} not found")
        
        # Parse date filters
        from_date = parse_iso_date(input_data.fromDate) if input_data.fromDate else None
        to_date = parse_iso_date(input_data.toDate) if input_data.toDate else None
        
        # Fetch discussions with filters
        discussions = await discussion_repo.get_discussions_for_feature(
            feature_memory_id=input_data.featureMemoryId,
            decision_types=input_data.decisionTypes,
            from_date=from_date,
            to_date=to_date,
        )
        
        # Map to timeline items
        timeline_items = [
            ContextMapper.map_timeline_item(d).model_dump()
            for d in discussions
        ]
        
        # Group by date for better readability
        timeline_by_date: Dict[str, List[Dict[str, Any]]] = {}
        for item in timeline_items:
            date_key = item.get("meetingDate") or item.get("recordedAt", "").split("T")[0]
            if date_key not in timeline_by_date:
                timeline_by_date[date_key] = []
            timeline_by_date[date_key].append(item)
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="get_discussion_timeline",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="success",
        )
        
        logger.info(
            "Discussion timeline fetched",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            discussions_count=len(discussions),
        )
        
        return {
            "featureMemoryId": input_data.featureMemoryId,
            "timeline": timeline_items,
            "timelineByDate": timeline_by_date,
            "totalDiscussions": len(discussions),
            "filters": {
                "decisionTypes": input_data.decisionTypes,
                "fromDate": input_data.fromDate,
                "toDate": input_data.toDate,
            }
        }
    
    except Exception as e:
        logger.error(
            "Failed to get discussion timeline",
            error=str(e),
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        await audit_logger.log_tool_access(
            tool_name="get_discussion_timeline",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="error",
            error_message=str(e),
        )
        raise
