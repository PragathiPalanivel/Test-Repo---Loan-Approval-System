"""MCP Server: Notification System - Logs decisions and handles notifications."""
import json
import uuid
from datetime import datetime
from mcp.server import Server
from mcp.types import TextContent, CallToolResult
import logging

logger = logging.getLogger(__name__)

# In-memory audit trail (in production, use persistent storage)
AUDIT_TRAIL = []


def create_notification_system_server() -> Server:
    """Create and configure the Notification System MCP server."""
    server = Server("notification-system")

    @server.call_tool()
    async def log_decision(
        application_id: str,
        decision: str,
        risk_score: float,
        confidence_level: float,
    ) -> CallToolResult:
        """Log a decision in the audit trail."""
        try:
            case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}"
            timestamp = datetime.utcnow().isoformat() + "Z"

            audit_entry = {
                "case_id": case_id,
                "application_id": application_id,
                "decision": decision,
                "risk_score": risk_score,
                "confidence_level": confidence_level,
                "timestamp": timestamp,
                "status": "logged",
            }

            AUDIT_TRAIL.append(audit_entry)

            logger.info(f"Decision logged: {case_id} - {application_id}: {decision}")

            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(audit_entry))],
                is_error=False,
            )
        except Exception as e:
            logger.error(f"Error logging decision: {e}")
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def send_notification(
        application_id: str,
        decision: str,
        applicant_email: str = "applicant@example.com",
    ) -> CallToolResult:
        """Send notification to applicant."""
        try:
            notification = {
                "application_id": application_id,
                "recipient": applicant_email,
                "decision": decision,
                "sent_at": datetime.utcnow().isoformat() + "Z",
                "status": "sent",
                "message": _generate_notification_message(decision),
            }

            logger.info(f"Notification sent to {applicant_email}: {decision}")

            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(notification))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def get_audit_trail(application_id: str) -> CallToolResult:
        """Retrieve audit trail for an application."""
        try:
            trail = [entry for entry in AUDIT_TRAIL if entry["application_id"] == application_id]
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"audit_trail": trail}))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def create_summary(
        application_id: str,
        decision: str,
        risk_score: float,
        key_factors: str,
    ) -> CallToolResult:
        """Create a decision summary."""
        try:
            factors = json.loads(key_factors) if isinstance(key_factors, str) else key_factors

            summary = {
                "application_id": application_id,
                "decision": decision,
                "risk_score": risk_score,
                "key_factors": factors,
                "summary_text": _generate_summary_text(decision, risk_score, factors),
                "created_at": datetime.utcnow().isoformat() + "Z",
            }

            logger.info(f"Summary created for {application_id}")

            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(summary))],
                is_error=False,
            )
        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    return server


def _generate_notification_message(decision: str) -> str:
    """Generate a notification message based on decision."""
    messages = {
        "Approve": "Congratulations! Your loan application has been approved. You will receive further details shortly.",
        "Reject": "We regret to inform you that your loan application has been rejected. Please contact support for more information.",
        "Review": "Your loan application is under review. We will contact you within 2-3 business days with an update.",
    }
    return messages.get(decision, "Your loan application is being processed.")


def _generate_summary_text(decision: str, risk_score: float, factors: list) -> str:
    """Generate a human-readable summary text."""
    summary = f"Decision: {decision}\n"
    summary += f"Risk Score: {risk_score}/100\n"
    summary += "Key Factors:\n"
    for i, factor in enumerate(factors, 1):
        summary += f"  {i}. {factor}\n"
    return summary


def get_audit_trail() -> list:
    """Get current audit trail (for testing/debugging)."""
    return AUDIT_TRAIL


def clear_audit_trail():
    """Clear audit trail (for testing)."""
    global AUDIT_TRAIL
    AUDIT_TRAIL = []


if __name__ == "__main__":
    import asyncio

    async def main():
        server = create_notification_system_server()
        print("Notification System MCP Server created successfully")

    asyncio.run(main())
