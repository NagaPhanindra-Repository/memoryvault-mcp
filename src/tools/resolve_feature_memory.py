"""Resolve feature memory by Jira story or feature identifiers."""

from typing import Dict, Any, List
from src.schemas.tool_schemas import ResolveFeatureMemoryInput
from src.schemas.context_schemas import ResolveResult
from src.data.repositories import FeatureMemoryRepository
from src.auth import access_control, audit_logger
from src.utils.logger import logger


async def resolve_feature_memory(
    input_data: ResolveFeatureMemoryInput,
    repo: FeatureMemoryRepository,
) -> Dict[str, Any]:
    """
    Resolve feature memory by story key, ID, or name with priority-based matching.
    
    Priority:
    1. Exact jira_story_key
    2. Exact jira_story_id  
    3. Exact feature memory ID
    4. Fuzzy match on title/story name
    
    Returns:
        Dictionary with results, count, and confidence level
    """
    try:
        # Access control check
        await access_control.check_user_access(input_data.userId)
        
        logger.info(
            "Resolving feature memory",
            user_id=input_data.userId,
            story_key=input_data.storyKey,
            story_id=input_data.storyId,
        )
        
        results: List[Dict[str, Any]] = []
        match_reason = ""
        confidence = "none"
        
        # Priority 1: Exact story key match
        if input_data.storyKey:
            results = await repo.find_by_story_key(input_data.storyKey, input_data.userId)
            if results:
                match_reason = "Exact Jira story key match"
                confidence = "high"
        
        # Priority 2: Exact story ID match
        if not results and input_data.storyId:
            results = await repo.find_by_story_id(input_data.storyId, input_data.userId)
            if results:
                match_reason = "Exact Jira story ID match"
                confidence = "high"
        
        # Priority 3: Exact feature memory ID match
        if not results and input_data.featureId:
            result = await repo.find_by_id(input_data.featureId, input_data.userId)
            if result:
                results = [result]
                match_reason = "Exact feature memory ID match"
                confidence = "high"
        
        # Priority 4: Fuzzy title match
        if not results:
            search_title = input_data.storyName or input_data.featureName
            if search_title:
                results = await repo.find_by_title_fuzzy(search_title, input_data.userId)
                if results:
                    match_reason = "Fuzzy title match"
                    confidence = "medium" if len(results) > 1 else "high"
        
        # Map results to response format
        resolve_results = []
        for result in results:
            match_score = result.get("_match_score", 100)
            resolve_results.append(
                ResolveResult(
                    id=str(result["id"]),
                    title=result.get("title"),
                    jiraStoryKey=result.get("jira_story_key"),
                    jiraStoryId=result.get("jira_story_id"),
                    status=result.get("status", "active"),
                    matchScore=match_score,
                    matchReason=match_reason,
                ).model_dump()
            )
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="resolve_feature_memory",
            user_id=input_data.userId,
            parameters=input_data.model_dump(),
            result_status="success",
        )
        
        logger.info(
            "Feature memory resolved",
            user_id=input_data.userId,
            results_count=len(resolve_results),
            confidence=confidence,
        )
        
        return {
            "results": resolve_results,
            "count": len(resolve_results),
            "confidence": confidence,
            "matchReason": match_reason,
        }
    
    except Exception as e:
        logger.error("Failed to resolve feature memory", error=str(e), user_id=input_data.userId)
        await audit_logger.log_tool_access(
            tool_name="resolve_feature_memory",
            user_id=input_data.userId,
            parameters=input_data.model_dump(),
            result_status="error",
            error_message=str(e),
        )
        raise
