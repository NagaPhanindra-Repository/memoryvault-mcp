"""Pydantic schemas for context packets and responses."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class JiraInfo(BaseModel):
    """Jira integration and story information."""
    
    integrationId: Optional[str] = None
    project: Optional[str] = None
    assignee: Optional[str] = None
    storyType: Optional[str] = None
    storyStatus: Optional[str] = None
    storyUrl: Optional[str] = None


class GuidanceInfo(BaseModel):
    """Implementation guidance extracted from discussions."""
    
    requirements: List[str] = Field(default_factory=list)
    edgeCases: List[str] = Field(default_factory=list)
    changes: List[str] = Field(default_factory=list)
    conflicts: List[str] = Field(default_factory=list)
    clarifications: List[str] = Field(default_factory=list)
    unresolved: List[str] = Field(default_factory=list)


class TimelineItem(BaseModel):
    """Single timeline entry from discussion."""
    
    discussionId: str
    decisionType: str
    discussionText: str
    tags: List[str] = Field(default_factory=list)
    meetingDate: Optional[str] = None
    recordedAt: str
    author: Optional[str] = None


class AttachmentInfo(BaseModel):
    """Attachment metadata."""
    
    attachmentId: str
    fileName: str
    fileType: Optional[str] = None
    fileSize: Optional[int] = None
    uploadedAt: str
    uploadedBy: Optional[str] = None


class BranchInfo(BaseModel):
    """Git branch mapping information."""
    
    branchId: str
    branchName: str
    repositoryUrl: Optional[str] = None
    repositoryName: Optional[str] = None
    createdAt: str
    status: Optional[str] = None


class FeatureMemoryInfo(BaseModel):
    """Feature memory core information."""
    
    id: str
    jiraStoryKey: Optional[str] = None
    jiraStoryId: Optional[str] = None
    jiraStoryTitle: Optional[str] = None
    jiraStoryDescription: Optional[str] = None
    initialDescription: Optional[str] = None
    status: str
    createdAt: str
    updatedAt: str


class ContextPacket(BaseModel):
    """Complete context packet for AI agents."""
    
    featureMemory: FeatureMemoryInfo
    jira: Optional[JiraInfo] = None
    guidance: GuidanceInfo
    timeline: List[TimelineItem] = Field(default_factory=list)
    attachments: List[AttachmentInfo] = Field(default_factory=list)
    branches: List[BranchInfo] = Field(default_factory=list)


class ResolveResult(BaseModel):
    """Result from resolve_feature_memory."""
    
    id: str
    title: Optional[str] = None
    jiraStoryKey: Optional[str] = None
    jiraStoryId: Optional[str] = None
    status: str
    matchScore: int = Field(description="Match confidence score 0-100")
    matchReason: str = Field(description="Why this matched")


class HealthCheckResult(BaseModel):
    """Health check status."""
    
    status: str
    database: str
    timestamp: str
    version: str
    readOnly: bool
