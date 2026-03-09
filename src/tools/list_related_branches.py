"""List related git branches for a feature memory."""

from typing import Dict, Any
from src.schemas.tool_schemas import ListRelatedBranchesInput
from src.data.repositories import BranchRepository, FeatureMemoryRepository
from src.data.mappers import ContextMapper
from src.auth import access_control, audit_logger
from src.utils.logger import logger
from src.config import settings


async def list_related_branches(
    input_data: ListRelatedBranchesInput,
    feature_repo: FeatureMemoryRepository,
    branch_repo: BranchRepository,
) -> Dict[str, Any]:
    """
    List git branches related to a feature memory.
    
    Returns branch mappings with repository information.
    """
    try:
        # Access control
        await access_control.check_user_access(input_data.userId, input_data.featureMemoryId)
        
        logger.info(
            "Listing related branches",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        
        # Verify feature memory exists
        feature_memory = await feature_repo.find_by_id(
            input_data.featureMemoryId,
            input_data.userId
        )
        
        if not feature_memory:
            raise ValueError(f"Feature memory {input_data.featureMemoryId} not found")
        
        # Check if branch mappings are enabled
        if not settings.ENABLE_BRANCH_MAPPINGS:
            return {
                "featureMemoryId": input_data.featureMemoryId,
                "branches": [],
                "count": 0,
                "message": "Branch mappings are disabled",
            }
        
        # Fetch branches
        branches = await branch_repo.get_branches_for_feature(
            input_data.featureMemoryId
        )
        
        # Map to response format
        branch_list = [
            ContextMapper.map_branch(b).model_dump()
            for b in branches
        ]
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="list_related_branches",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="success",
        )
        
        logger.info(
            "Related branches listed",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            branches_count=len(branch_list),
        )
        
        return {
            "featureMemoryId": input_data.featureMemoryId,
            "featureTitle": feature_memory.get("title"),
            "jiraStoryKey": feature_memory.get("jira_story_key"),
            "branches": branch_list,
            "count": len(branch_list),
        }
    
    except Exception as e:
        logger.error(
            "Failed to list related branches",
            error=str(e),
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        await audit_logger.log_tool_access(
            tool_name="list_related_branches",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="error",
            error_message=str(e),
        )
        raise
