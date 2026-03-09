"""Unit tests for access control."""

import pytest
from src.auth.access_control import AccessControl, AccessDeniedError
from src.config import settings


@pytest.mark.asyncio
async def test_check_user_access_valid():
    """Test access check with valid user ID."""
    access_control = AccessControl()
    
    result = await access_control.check_user_access("valid-user-123")
    
    assert result is True


@pytest.mark.asyncio
async def test_check_user_access_no_user_id():
    """Test access check without user ID."""
    access_control = AccessControl()
    
    with pytest.raises(AccessDeniedError, match="User ID is required"):
        await access_control.check_user_access("")


@pytest.mark.asyncio
async def test_check_write_access_read_only_mode(monkeypatch):
    """Test write access check when in read-only mode."""
    access_control = AccessControl()
    
    # Ensure READ_ONLY_MODE is True
    monkeypatch.setattr(settings, "READ_ONLY_MODE", True)
    
    with pytest.raises(AccessDeniedError, match="read-only mode"):
        await access_control.check_write_access("user-123")


def test_validate_user_scope_match():
    """Test user scope validation with matching users."""
    access_control = AccessControl()
    
    result = access_control.validate_user_scope("user-123", "user-123")
    
    assert result is True


def test_validate_user_scope_mismatch():
    """Test user scope validation with different users."""
    access_control = AccessControl()
    
    with pytest.raises(AccessDeniedError, match="belongs to different user"):
        access_control.validate_user_scope("user-123", "user-456")
