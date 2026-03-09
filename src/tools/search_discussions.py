"""Search discussions across feature memories with filters."""

from typing import Dict, Any
from src.schemas.tool_schemas import SearchDiscussionsInput
from src.data.repositories import DiscussionRepository
from src.data.mappers import ContextMapper
from src.auth import access_control, audit_logger
from src.utils.logger import logger
from src.config import settings


async def search_discussions(
    input_data: SearchDiscussionsInput,
    discussion_repo: DiscussionRepository,
) -> Dict[str, Any]:
    """
    Search discussions with text query and multiple filters.
    
    Filters:
    - query: Text search in discussion_text
    - storyKey: Filter by Jira story key
    - featureMemoryId: Filter by feature memory
    - decisionType: Filter by decision type
    - tags: Filter by tags (any match)
    - limit: Max results to return
    """
    try:
        # Access control
        await access_control.check_user_access(input_data.userId)
        
        logger.info(
            "Searching discussions",
            user_id=input_data.userId,
            query=input_data.query,
            filters={
                "storyKey": input_data.storyKey,
                "featureMemoryId": input_data.featureMemoryId,
                "decisionType": input_data.decisionType,
                "tags": input_data.tags,
            }
        )
        
        # Apply limit cap
        limit = min(input_data.limit or 50, settings.MAX_SEARCH_RESULTS)
        
        # Search discussions
        discussions = await discussion_repo.search_discussions(
            user_id=input_data.userId,
            search_query=input_data.query,
            story_key=input_data.storyKey,
            feature_memory_id=input_data.featureMemoryId,
            decision_type=input_data.decisionType,
            tags=input_data.tags,
            limit=limit,
        )
        
        # Map to response format
        results = []
        for discussion in discussions:
            timeline_item = ContextMapper.map_timeline_item(discussion)
            result = timeline_item.model_dump()
            
            # Add feature context
            result["featureMemoryId"] = str(discussion.get("feature_memory_id"))
            result["jiraStoryKey"] = discussion.get("jira_story_key")
            result["featureTitle"] = discussion.get("feature_title")
            
            # Add search snippet
            text = discussion.get("discussion_text", "")
            query_lower = input_data.query.lower()
            if query_lower in text.lower():
                # Extract snippet around match
                match_pos = text.lower().find(query_lower)
                start = max(0, match_pos - 50)
                end = min(len(text), match_pos + len(input_data.query) + 50)
                snippet = text[start:end]
                if start > 0:
                    snippet = "..." + snippet
                if end < len(text):
                    snippet = snippet + "..."
                result["snippet"] = snippet
            
            results.append(result)
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="search_discussions",
            user_id=input_data.userId,
            parameters={"query": input_data.query},
            result_status="success",
        )
        
        logger.info(
            "Discussion search completed",
            user_id=input_data.userId,
            query=input_data.query,
            results_count=len(results),
        )
        
        return {
            "results": results,
            "count": len(results),
            "query": input_data.query,
            "filters": {
                "storyKey": input_data.storyKey,
                "featureMemoryId": input_data.featureMemoryId,
                "decisionType": input_data.decisionType,
                "tags": input_data.tags,
            },
            "limit": limit,
        }
    
    except Exception as e:
        logger.error(
            "Failed to search discussions",
            error=str(e),
            user_id=input_data.userId,
            query=input_data.query,
        )
        await audit_logger.log_tool_access(
            tool_name="search_discussions",
            user_id=input_data.userId,
            parameters={"query": input_data.query},
            result_status="error",
            error_message=str(e),
        )
        raise
