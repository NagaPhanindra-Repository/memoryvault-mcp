"""Pydantic schemas for MCP tool inputs."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ResolveFeatureMemoryInput(BaseModel):
    """Input schema for resolve_feature_memory tool."""
    
    storyKey: Optional[str] = Field(None, description="Jira story key (e.g., PROJ-123)")
    storyId: Optional[str] = Field(None, description="Jira story ID")
    storyName: Optional[str] = Field(None, description="Jira story title")
    featureName: Optional[str] = Field(None, description="Feature memory title")
    featureId: Optional[str] = Field(None, description="Feature memory UUID")
    userId: str = Field(..., description="User ID for scoping access")


class GetFeatureMemoryContextInput(BaseModel):
    """Input schema for get_feature_memory_context tool."""
    
    featureMemoryId: str = Field(..., description="Feature memory UUID")
    includeDiscussions: bool = Field(True, description="Include discussion timeline")
    includeAttachments: bool = Field(True, description="Include attachment metadata")
    includeBranches: bool = Field(True, description="Include git branch mappings")
    userId: str = Field(..., description="User ID for access control")


class GetDiscussionTimelineInput(BaseModel):
    """Input schema for get_discussion_timeline tool."""
    
    featureMemoryId: str = Field(..., description="Feature memory UUID")
    decisionTypes: Optional[List[str]] = Field(
        None, 
        description="Filter by decision types: requirement, edge-case, change, conflict, clarification"
    )
    fromDate: Optional[str] = Field(None, description="Start date (ISO format)")
    toDate: Optional[str] = Field(None, description="End date (ISO format)")
    userId: str = Field(..., description="User ID for access control")


class SearchDiscussionsInput(BaseModel):
    """Input schema for search_discussions tool."""
    
    query: str = Field(..., description="Search query string")
    storyKey: Optional[str] = Field(None, description="Filter by Jira story key")
    featureMemoryId: Optional[str] = Field(None, description="Filter by feature memory ID")
    decisionType: Optional[str] = Field(None, description="Filter by decision type")
    tags: Optional[List[str]] = Field(None, description="Filter by tags")
    limit: Optional[int] = Field(50, description="Maximum results to return")
    userId: str = Field(..., description="User ID for scoping access")


class GetChangeGuidanceInput(BaseModel):
    """Input schema for get_change_guidance tool."""
    
    featureMemoryId: str = Field(..., description="Feature memory UUID")
    userId: str = Field(..., description="User ID for access control")


class ListRelatedBranchesInput(BaseModel):
    """Input schema for list_related_branches tool."""
    
    featureMemoryId: str = Field(..., description="Feature memory UUID")
    userId: str = Field(..., description="User ID for access control")
