"""Unit tests for context mapper."""

import pytest
from datetime import datetime
from src.data.mappers import ContextMapper
from src.schemas.context_schemas import FeatureMemoryInfo, GuidanceInfo


def test_map_feature_memory():
    """Test mapping feature memory from database row."""
    row = {
        "id": "test-uuid",
        "jira_story_key": "PROJ-123",
        "jira_story_id": "10001",
        "jira_story_title": "Test Story",
        "initial_description": "Description",
        "status": "active",
        "created_at": datetime(2026, 1, 1, 12, 0, 0),
        "updated_at": datetime(2026, 3, 1, 12, 0, 0),
    }
    
    result = ContextMapper.map_feature_memory(row)
    
    assert isinstance(result, FeatureMemoryInfo)
    assert result.id == "test-uuid"
    assert result.jiraStoryKey == "PROJ-123"
    assert result.status == "active"


def test_extract_guidance():
    """Test extracting guidance from discussions."""
    discussions = [
        {
            "id": "disc-1",
            "decision_type": "requirement",
            "discussion_text": "Must support retry",
        },
        {
            "id": "disc-2",
            "decision_type": "edge-case",
            "discussion_text": "Handle network timeout",
        },
        {
            "id": "disc-3",
            "decision_type": "conflict",
            "discussion_text": "Retry count debated",
        },
        {
            "id": "disc-4",
            "decision_type": "change",
            "discussion_text": "Increased timeout to 30s",
        },
    ]
    
    guidance = ContextMapper.extract_guidance(discussions)
    
    assert isinstance(guidance, GuidanceInfo)
    assert len(guidance.requirements) == 1
    assert "Must support retry" in guidance.requirements
    assert len(guidance.edgeCases) == 1
    assert len(guidance.conflicts) == 1
    assert len(guidance.changes) == 1
    assert len(guidance.unresolved) == 1  # Conflict without "resolved"


def test_extract_guidance_empty():
    """Test extracting guidance from empty discussions."""
    guidance = ContextMapper.extract_guidance([])
    
    assert isinstance(guidance, GuidanceInfo)
    assert len(guidance.requirements) == 0
    assert len(guidance.edgeCases) == 0
    assert len(guidance.conflicts) == 0


def test_map_timeline_item():
    """Test mapping discussion to timeline item."""
    discussion = {
        "id": "disc-123",
        "decision_type": "requirement",
        "discussion_text": "Test requirement",
        "tags": ["important", "backend"],
        "meeting_date": datetime(2026, 3, 1),
        "recorded_at": datetime(2026, 3, 1, 14, 30, 0),
        "author_name": "Jane Doe",
    }
    
    timeline_item = ContextMapper.map_timeline_item(discussion)
    
    assert timeline_item.discussionId == "disc-123"
    assert timeline_item.decisionType == "requirement"
    assert timeline_item.discussionText == "Test requirement"
    assert len(timeline_item.tags) == 2
    assert timeline_item.author == "Jane Doe"
