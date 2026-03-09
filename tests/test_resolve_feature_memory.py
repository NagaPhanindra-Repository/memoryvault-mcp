"""Unit tests for resolve_feature_memory tool."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from src.tools import resolve_feature_memory
from src.schemas.tool_schemas import ResolveFeatureMemoryInput
from src.data.repositories import FeatureMemoryRepository


@pytest.mark.asyncio
async def test_resolve_by_story_key():
    """Test resolving feature memory by exact story key."""
    # Mock repository
    repo = MagicMock(spec=FeatureMemoryRepository)
    repo.find_by_story_key = AsyncMock(return_value=[
        {
            "id": "test-uuid-123",
            "title": "Test Feature",
            "jira_story_key": "PROJ-123",
            "jira_story_id": "10001",
            "status": "active",
            "created_at": None,
            "updated_at": None,
        }
    ])
    
    # Create input
    input_data = ResolveFeatureMemoryInput(
        storyKey="PROJ-123",
        userId="test-user"
    )
    
    # Execute
    result = await resolve_feature_memory(input_data, repo)
    
    # Assert
    assert result["count"] == 1
    assert result["confidence"] == "high"
    assert result["results"][0]["jiraStoryKey"] == "PROJ-123"
    assert result["matchReason"] == "Exact Jira story key match"


@pytest.mark.asyncio
async def test_resolve_by_story_id():
    """Test resolving feature memory by story ID when key not provided."""
    # Mock repository
    repo = MagicMock(spec=FeatureMemoryRepository)
    repo.find_by_story_key = AsyncMock(return_value=[])
    repo.find_by_story_id = AsyncMock(return_value=[
        {
            "id": "test-uuid-456",
            "title": "Another Feature",
            "jira_story_key": "PROJ-456",
            "jira_story_id": "10002",
            "status": "active",
            "created_at": None,
            "updated_at": None,
        }
    ])
    
    # Create input
    input_data = ResolveFeatureMemoryInput(
        storyId="10002",
        userId="test-user"
    )
    
    # Execute
    result = await resolve_feature_memory(input_data, repo)
    
    # Assert
    assert result["count"] == 1
    assert result["confidence"] == "high"
    assert result["matchReason"] == "Exact Jira story ID match"


@pytest.mark.asyncio
async def test_resolve_no_match():
    """Test when no feature memory is found."""
    # Mock repository
    repo = MagicMock(spec=FeatureMemoryRepository)
    repo.find_by_story_key = AsyncMock(return_value=[])
    repo.find_by_story_id = AsyncMock(return_value=[])
    repo.find_by_id = AsyncMock(return_value=None)
    repo.find_by_title_fuzzy = AsyncMock(return_value=[])
    
    # Create input
    input_data = ResolveFeatureMemoryInput(
        storyKey="PROJ-999",
        userId="test-user"
    )
    
    # Execute
    result = await resolve_feature_memory(input_data, repo)
    
    # Assert
    assert result["count"] == 0
    assert result["confidence"] == "none"


@pytest.mark.asyncio
async def test_resolve_fuzzy_match():
    """Test fuzzy title matching."""
    # Mock repository
    repo = MagicMock(spec=FeatureMemoryRepository)
    repo.find_by_story_key = AsyncMock(return_value=[])
    repo.find_by_story_id = AsyncMock(return_value=[])
    repo.find_by_id = AsyncMock(return_value=None)
    repo.find_by_title_fuzzy = AsyncMock(return_value=[
        {
            "id": "test-uuid-789",
            "title": "Payment Retry Feature",
            "jira_story_key": "PROJ-789",
            "jira_story_id": None,
            "status": "active",
            "_match_score": 85,
            "created_at": None,
            "updated_at": None,
        }
    ])
    
    # Create input
    input_data = ResolveFeatureMemoryInput(
        featureName="payment retry",
        userId="test-user"
    )
    
    # Execute
    result = await resolve_feature_memory(input_data, repo)
    
    # Assert
    assert result["count"] == 1
    assert result["confidence"] == "high"
    assert result["matchReason"] == "Fuzzy title match"
    assert result["results"][0]["matchScore"] == 85
