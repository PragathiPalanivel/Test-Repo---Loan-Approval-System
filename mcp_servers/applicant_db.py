"""MCP Server: Applicant Database - Provides applicant profile and credit history information."""
import json
from typing import Optional
from mcp.server import Server
from mcp.types import Tool, TextContent, CallToolResult
import logging

logger = logging.getLogger(__name__)


def create_applicant_db_server() -> Server:
    """Create and configure the Applicant DB MCP server."""
    server = Server("applicant-db")

    @server.call_tool()
    async def get_applicant_profile(applicant_id: str) -> CallToolResult:
        """Retrieve applicant profile and credit history."""
        try:
            profile = _fetch_applicant_data(applicant_id)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(profile))],
                is_error=False,
            )
        except Exception as e:
            logger.error(f"Error fetching applicant profile: {e}")
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def analyze_employment_stability(
        applicant_id: str,
        employment_type: str,
        years_in_employment: int,
    ) -> CallToolResult:
        """Analyze employment stability."""
        try:
            analysis = _analyze_employment(employment_type, years_in_employment)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(analysis))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def validate_application_completeness(application_data: str) -> CallToolResult:
        """Check application completeness."""
        try:
            app_dict = json.loads(application_data)
            required_fields = [
                "applicant_id",
                "age",
                "income",
                "employment_type",
                "credit_score",
                "loan_amount",
                "tenure_months",
                "existing_liabilities",
                "location",
            ]
            missing_fields = [f for f in required_fields if f not in app_dict or app_dict[f] is None]
            flags = {
                "is_complete": len(missing_fields) == 0,
                "missing_fields": missing_fields,
                "completeness_percentage": ((len(required_fields) - len(missing_fields)) / len(required_fields)) * 100,
            }
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(flags))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    return server


def _fetch_applicant_data(applicant_id: str) -> dict:
    """Fetch applicant profile data (mock database)."""
    mock_data = {
        "applicant_id": applicant_id,
        "age": 35,
        "income_monthly": 5000,
        "employment_type": "salaried",
        "employment_years": 5,
        "credit_score": 720,
        "credit_history": [
            {"year": 2023, "score": 700},
            {"year": 2022, "score": 680},
            {"year": 2021, "score": 650},
        ],
        "previous_loans": 2,
        "default_history": False,
        "existing_liabilities": 15000,
        "debt_accounts": ["mortgage", "auto_loan"],
        "income_stability_score": 85,
        "employment_risk": "low",
    }
    return mock_data


def _analyze_employment(employment_type: str, years: int) -> dict:
    """Analyze employment stability based on type and duration."""
    risk_map = {
        "salaried": {"risk": "low", "stability": 90},
        "self_employed": {"risk": "medium", "stability": 70},
        "contract": {"risk": "medium", "stability": 65},
        "seasonal": {"risk": "high", "stability": 40},
        "unemployed": {"risk": "high", "stability": 0},
    }

    base_stability = risk_map.get(employment_type.lower(), {"risk": "high", "stability": 50})

    # Adjust based on years in employment
    if years >= 5:
        base_stability["stability"] = min(base_stability["stability"] + 10, 100)
    elif years < 1:
        base_stability["stability"] = max(base_stability["stability"] - 20, 0)

    return {
        "employment_type": employment_type,
        "years_in_employment": years,
        "employment_risk": base_stability["risk"],
        "stability_score": base_stability["stability"],
    }


if __name__ == "__main__":
    import asyncio

    async def main():
        server = create_applicant_db_server()
        print("Applicant DB MCP Server created successfully")

    asyncio.run(main())
