"""Access control and authorization."""

from typing import Optional
from src.config import settings
from src.utils.logger import logger


class AccessDeniedError(Exception):
    """Raised when user access is denied."""
    pass


class AccessControl:
    """Manages user access control and authorization."""
    
    @staticmethod
    async def check_user_access(user_id: str, resource_id: Optional[str] = None) -> bool:
        """
        Check if user has access to the requested resource.
        
        Args:
            user_id: User identifier
            resource_id: Optional resource (feature memory, discussion, etc.) ID
            
        Returns:
            True if access granted
            
        Raises:
            AccessDeniedError: If access is denied
        """
        if not user_id:
            logger.warning("Access check failed: missing user_id")
            raise AccessDeniedError("User ID is required")
        
        # In production, implement actual user validation:
        # - Verify user exists in system
        # - Check user permissions/roles
        # - Verify resource ownership if resource_id provided
        # - Check tenant isolation
        
        logger.debug("Access granted", user_id=user_id, resource_id=resource_id)
        return True
    
    @staticmethod
    async def check_write_access(user_id: str) -> bool:
        """
        Check if user has write access (for future write operations).
        
        Args:
            user_id: User identifier
            
        Returns:
            True if write access granted
            
        Raises:
            AccessDeniedError: If write access denied
        """
        # Check if server is in read-only mode
        if settings.READ_ONLY_MODE:
            logger.warning("Write access denied: server in read-only mode", user_id=user_id)
            raise AccessDeniedError("Server is in read-only mode")
        
        # Check user write permissions
        await AccessControl.check_user_access(user_id)
        
        return True
    
    @staticmethod
    def validate_user_scope(user_id: str, resource_user_id: str) -> bool:
        """
        Validate that resource belongs to the requesting user.
        
        Args:
            user_id: Requesting user ID
            resource_user_id: User ID associated with the resource
            
        Returns:
            True if user matches
            
        Raises:
            AccessDeniedError: If user mismatch
        """
        if user_id != resource_user_id:
            logger.warning(
                "User scope violation",
                requesting_user=user_id,
                resource_user=resource_user_id
            )
            raise AccessDeniedError("Access denied: resource belongs to different user")
        
        return True


# Global access control instance
access_control = AccessControl()
