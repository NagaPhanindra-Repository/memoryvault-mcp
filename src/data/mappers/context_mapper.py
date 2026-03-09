"""Mappers for transforming database results to context packets."""

from typing import List, Dict, Any, Optional
from src.schemas.context_schemas import (
    ContextPacket,
    FeatureMemoryInfo,
    JiraInfo,
    GuidanceInfo,
    TimelineItem,
    AttachmentInfo,
    BranchInfo,
)
from src.utils.time_utils import date_to_string


class ContextMapper:
    """Maps database results to context packet schemas."""
    
    @staticmethod
    def map_feature_memory(row: Dict[str, Any]) -> FeatureMemoryInfo:
        """Map database row to FeatureMemoryInfo."""
        return FeatureMemoryInfo(
            id=str(row["id"]),
            jiraStoryKey=row.get("jira_story_key"),
            jiraStoryId=row.get("jira_story_id"),
            jiraStoryTitle=row.get("jira_story_title"),
            jiraStoryDescription=row.get("jira_story_description"),
            initialDescription=row.get("initial_description"),
            status=row.get("status", "active"),
            createdAt=date_to_string(row.get("created_at")),
            updatedAt=date_to_string(row.get("updated_at")),
        )
    
    @staticmethod
    def map_jira_info(
        feature_row: Dict[str, Any],
        integration_row: Optional[Dict[str, Any]] = None,
        project_row: Optional[Dict[str, Any]] = None,
    ) -> Optional[JiraInfo]:
        """Map Jira information from multiple sources."""
        if not feature_row.get("jira_integration_id"):
            return None
        
        # Build Jira URL if we have the integration base_url and story key
        story_url = None
        if integration_row and integration_row.get("base_url") and feature_row.get("jira_story_key"):
            base = integration_row["base_url"].rstrip("/")
            story_url = f"{base}/browse/{feature_row['jira_story_key']}"
        
        return JiraInfo(
            integrationId=str(feature_row.get("jira_integration_id")) if feature_row.get("jira_integration_id") else None,
            project=project_row.get("project_name") if project_row else feature_row.get("jira_project_name"),
            assignee=feature_row.get("jira_assignee"),
            storyType=feature_row.get("jira_story_type"),
            storyStatus=feature_row.get("jira_status"),
            storyUrl=story_url,
        )
    
    @staticmethod
    def map_timeline_item(discussion_row: Dict[str, Any]) -> TimelineItem:
        """Map discussion row to TimelineItem."""
        return TimelineItem(
            discussionId=str(discussion_row["id"]),
            decisionType=discussion_row.get("decision_type", "clarification"),
            discussionText=discussion_row.get("discussion_text", ""),
            tags=discussion_row.get("tags", []) or [],
            meetingDate=date_to_string(discussion_row.get("meeting_date")),
            recordedAt=date_to_string(discussion_row.get("recorded_at")),
            author=discussion_row.get("author_name"),
        )
    
    @staticmethod
    def map_attachment(attachment_row: Dict[str, Any]) -> AttachmentInfo:
        """Map attachment row to AttachmentInfo."""
        return AttachmentInfo(
            attachmentId=str(attachment_row["id"]),
            fileName=attachment_row.get("file_name", ""),
            fileType=attachment_row.get("file_type"),
            fileSize=attachment_row.get("file_size"),
            uploadedAt=date_to_string(attachment_row.get("uploaded_at")),
            uploadedBy=attachment_row.get("uploaded_by"),
        )
    
    @staticmethod
    def map_branch(branch_row: Dict[str, Any]) -> BranchInfo:
        """Map branch row to BranchInfo."""
        return BranchInfo(
            branchId=str(branch_row["id"]),
            branchName=branch_row.get("branch_name", ""),
            repositoryUrl=branch_row.get("repository_url"),
            repositoryName=branch_row.get("repository_name"),
            createdAt=date_to_string(branch_row.get("created_at")),
            status=branch_row.get("status"),
        )
    
    @staticmethod
    def extract_guidance(discussions: List[Dict[str, Any]]) -> GuidanceInfo:
        """Extract guidance information from discussions grouped by decision type."""
        guidance = GuidanceInfo()
        
        for discussion in discussions:
            decision_type = discussion.get("decision_type", "")
            text = discussion.get("discussion_text", "")
            
            if not text:
                continue
            
            if decision_type == "requirement":
                guidance.requirements.append(text)
            elif decision_type == "edge-case":
                guidance.edgeCases.append(text)
            elif decision_type == "change":
                guidance.changes.append(text)
            elif decision_type == "conflict":
                guidance.conflicts.append(text)
                # Also add to unresolved if not explicitly resolved
                if "resolved" not in text.lower():
                    guidance.unresolved.append(text)
            elif decision_type == "clarification":
                guidance.clarifications.append(text)
        
        return guidance
    
    @staticmethod
    def build_context_packet(
        feature_memory: Dict[str, Any],
        discussions: List[Dict[str, Any]],
        attachments: List[Dict[str, Any]],
        branches: List[Dict[str, Any]],
        jira_integration: Optional[Dict[str, Any]] = None,
        jira_project: Optional[Dict[str, Any]] = None,
    ) -> ContextPacket:
        """Build complete context packet from database results."""
        
        return ContextPacket(
            featureMemory=ContextMapper.map_feature_memory(feature_memory),
            jira=ContextMapper.map_jira_info(feature_memory, jira_integration, jira_project),
            guidance=ContextMapper.extract_guidance(discussions),
            timeline=[ContextMapper.map_timeline_item(d) for d in discussions],
            attachments=[ContextMapper.map_attachment(a) for a in attachments],
            branches=[ContextMapper.map_branch(b) for b in branches],
        )
