"""Get implementation guidance extracted from discussions."""

from typing import Dict, Any
from src.schemas.tool_schemas import GetChangeGuidanceInput
from src.data.repositories import DiscussionRepository, FeatureMemoryRepository
from src.data.mappers import ContextMapper
from src.auth import access_control, audit_logger
from src.utils.logger import logger


async def get_change_guidance(
    input_data: GetChangeGuidanceInput,
    feature_repo: FeatureMemoryRepository,
    discussion_repo: DiscussionRepository,
) -> Dict[str, Any]:
    """
    Get implementation-ready guidance extracted from discussions.
    
    Returns:
    - requirements: Confirmed requirements
    - edgeCases: Edge cases to handle
    - changes: Recent changes to be aware of
    - conflicts: Unresolved conflicts
    - clarifications: Important clarifications
    - unresolved: Items needing resolution
    """
    try:
        # Access control
        await access_control.check_user_access(input_data.userId, input_data.featureMemoryId)
        
        logger.info(
            "Fetching change guidance",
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
        
        # Fetch all discussions
        discussions = await discussion_repo.get_discussions_for_feature(
            input_data.featureMemoryId
        )
        
        # Extract guidance using mapper
        guidance = ContextMapper.extract_guidance(discussions)
        
        # Get recent changes (last 10)
        recent_changes = await discussion_repo.get_latest_changes(
            input_data.featureMemoryId,
            limit=10
        )
        
        # Build implementation cautions
        implementation_cautions = []
        
        if guidance.conflicts:
            implementation_cautions.append(
                f"⚠️ {len(guidance.conflicts)} unresolved conflict(s) detected"
            )
        
        if guidance.changes:
            implementation_cautions.append(
                f"📝 {len(guidance.changes)} recent change(s) to consider"
            )
        
        if guidance.edgeCases:
            implementation_cautions.append(
                f"🔍 {len(guidance.edgeCases)} edge case(s) must be handled"
            )
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="get_change_guidance",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="success",
        )
        
        logger.info(
            "Change guidance extracted",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            requirements=len(guidance.requirements),
            edge_cases=len(guidance.edgeCases),
            conflicts=len(guidance.conflicts),
        )
        
        return {
            "featureMemoryId": input_data.featureMemoryId,
            "featureTitle": feature_memory.get("title"),
            "jiraStoryKey": feature_memory.get("jira_story_key"),
            "guidance": guidance.model_dump(),
            "implementationCautions": implementation_cautions,
            "recentChangesCount": len(recent_changes),
            "totalDiscussions": len(discussions),
        }
    
    except Exception as e:
        logger.error(
            "Failed to get change guidance",
            error=str(e),
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        await audit_logger.log_tool_access(
            tool_name="get_change_guidance",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="error",
            error_message=str(e),
        )
        raise
