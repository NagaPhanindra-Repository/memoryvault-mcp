"""Audit logging for security and compliance."""

from typing import Optional, Dict, Any
from datetime import datetime
from src.config import settings
from src.utils.logger import logger
from src.utils.time_utils import now_utc, format_iso_date


class AuditLogger:
    """Logs audit events for compliance and security monitoring."""
    
    @staticmethod
    async def log_tool_access(
        tool_name: str,
        user_id: str,
        feature_memory_id: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        result_status: str = "success",
        error_message: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        """
        Log MCP tool access for audit trail.
        
        Args:
            tool_name: Name of the MCP tool accessed
            user_id: User who accessed the tool
            feature_memory_id: Feature memory ID if applicable
            parameters: Sanitized tool parameters
            result_status: success, error, or denied
            error_message: Error details if failed
            ip_address: Client IP address
        """
        if not settings.ENABLE_AUDIT_LOG:
            return
        
        audit_entry = {
            "event_type": "tool_access",
            "tool_name": tool_name,
            "user_id": user_id,
            "feature_memory_id": feature_memory_id,
            "parameters": _sanitize_parameters(parameters),
            "result_status": result_status,
            "error_message": error_message,
            "ip_address": ip_address,
            "timestamp": format_iso_date(now_utc()),
        }
        
        # In production, write to dedicated audit log store
        # For now, log as structured event
        logger.info("audit_log", **audit_entry)
    
    @staticmethod
    async def log_data_access(
        user_id: str,
        resource_type: str,
        resource_id: str,
        action: str,
        ip_address: Optional[str] = None,
    ) -> None:
        """
        Log data access events.
        
        Args:
            user_id: User accessing data
            resource_type: Type of resource (feature_memory, discussion, etc.)
            resource_id: Resource identifier
            action: Action performed (read, search, etc.)
            ip_address: Client IP address
        """
        if not settings.ENABLE_AUDIT_LOG:
            return
        
        audit_entry = {
            "event_type": "data_access",
            "user_id": user_id,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "action": action,
            "ip_address": ip_address,
            "timestamp": format_iso_date(now_utc()),
        }
        
        logger.info("audit_log", **audit_entry)
    
    @staticmethod
    async def log_security_event(
        event_type: str,
        user_id: Optional[str],
        details: Dict[str, Any],
        severity: str = "warning",
        ip_address: Optional[str] = None,
    ) -> None:
        """
        Log security-related events.
        
        Args:
            event_type: Type of security event
            user_id: User involved (if applicable)
            details: Event details
            severity: info, warning, error, critical
            ip_address: Client IP address
        """
        audit_entry = {
            "event_type": "security_event",
            "security_event_type": event_type,
            "user_id": user_id,
            "details": details,
            "severity": severity,
            "ip_address": ip_address,
            "timestamp": format_iso_date(now_utc()),
        }
        
        # Always log security events regardless of ENABLE_AUDIT_LOG
        logger.warning("security_audit", **audit_entry)


def _sanitize_parameters(params: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Remove sensitive data from parameters before logging."""
    if not params:
        return {}
    
    # Remove sensitive fields
    sensitive_keys = {"password", "token", "secret", "api_key", "apiToken"}
    return {
        k: "***REDACTED***" if k.lower() in sensitive_keys else v
        for k, v in params.items()
    }


# Global audit logger instance
audit_logger = AuditLogger()
