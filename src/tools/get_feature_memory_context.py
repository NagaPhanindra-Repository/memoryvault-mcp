"""Get complete feature memory context with discussions, attachments, and branches."""

from typing import Dict, Any
from src.schemas.tool_schemas import GetFeatureMemoryContextInput
from src.data.repositories import (
    FeatureMemoryRepository,
    DiscussionRepository,
    JiraRepository,
    AttachmentRepository,
    BranchRepository,
)
from src.data.mappers import ContextMapper
from src.auth import access_control, audit_logger
from src.utils.logger import logger
from src.config import settings


async def get_feature_memory_context(
    input_data: GetFeatureMemoryContextInput,
    feature_repo: FeatureMemoryRepository,
    discussion_repo: DiscussionRepository,
    jira_repo: JiraRepository,
    attachment_repo: AttachmentRepository,
    branch_repo: BranchRepository,
) -> Dict[str, Any]:
    """
    Get complete context packet for a feature memory.
    
    Returns normalized JSON context packet with:
    - Feature memory metadata
    - Jira integration info
    - Discussion timeline
    - Implementation guidance
    - Attachments
    - Branch mappings
    """
    try:
        # Access control
        await access_control.check_user_access(input_data.userId, input_data.featureMemoryId)
        
        logger.info(
            "Fetching feature memory context",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        
        # Fetch feature memory
        feature_memory = await feature_repo.find_by_id(
            input_data.featureMemoryId,
            input_data.userId
        )
        
        if not feature_memory:
            raise ValueError(f"Feature memory {input_data.featureMemoryId} not found")
        
        # Fetch related data based on flags
        discussions = []
        if input_data.includeDiscussions:
            discussions = await discussion_repo.get_discussions_for_feature(
                input_data.featureMemoryId
            )
        
        attachments = []
        if input_data.includeAttachments:
            attachments = await attachment_repo.get_attachments_for_feature(
                input_data.featureMemoryId
            )
        
        branches = []
        if input_data.includeBranches and settings.ENABLE_BRANCH_MAPPINGS:
            branches = await branch_repo.get_branches_for_feature(
                input_data.featureMemoryId
            )
        
        # Fetch Jira integration info if available
        # Note: jira_project info is already joined in feature_memory query
        jira_integration = None
        if feature_memory.get("jira_integration_id"):
            jira_integration = await jira_repo.get_integration_by_id(
                str(feature_memory["jira_integration_id"]),
                input_data.userId
            )
        
        # Build context packet (jira_project data comes from feature_memory join)
        context_packet = ContextMapper.build_context_packet(
            feature_memory=feature_memory,
            discussions=discussions,
            attachments=attachments,
            branches=branches,
            jira_integration=jira_integration,
            jira_project=None,  # Already in feature_memory
        )
        
        # Audit log
        await audit_logger.log_tool_access(
            tool_name="get_feature_memory_context",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="success",
        )
        
        await audit_logger.log_data_access(
            user_id=input_data.userId,
            resource_type="feature_memory",
            resource_id=input_data.featureMemoryId,
            action="read_context",
        )
        
        logger.info(
            "Context packet built",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            discussions_count=len(discussions),
            attachments_count=len(attachments),
            branches_count=len(branches),
        )
        
        return context_packet.model_dump()
    
    except Exception as e:
        logger.error(
            "Failed to get feature memory context",
            error=str(e),
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
        )
        await audit_logger.log_tool_access(
            tool_name="get_feature_memory_context",
            user_id=input_data.userId,
            feature_memory_id=input_data.featureMemoryId,
            result_status="error",
            error_message=str(e),
        )
        raise
