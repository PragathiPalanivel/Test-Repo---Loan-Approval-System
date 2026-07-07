"""MCP Server: Risk Rules Database - Provides financial risk analysis and calculations."""
import json
from mcp.server import Server
from mcp.types import TextContent, CallToolResult
import logging

logger = logging.getLogger(__name__)


def create_risk_rules_db_server() -> Server:
    """Create and configure the Risk Rules DB MCP server."""
    server = Server("risk-rules-db")

    @server.call_tool()
    async def calculate_financial_metrics(
        monthly_income: float,
        monthly_debt: float,
        loan_amount: float,
        tenure_months: int,
    ) -> CallToolResult:
        """Calculate key financial metrics for risk assessment."""
        try:
            metrics = _calculate_financial_metrics(
                monthly_income,
                monthly_debt,
                loan_amount,
                tenure_months,
            )
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(metrics))],
                is_error=False,
            )
        except Exception as e:
            logger.error(f"Error calculating financial metrics: {e}")
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def assess_credit_risk(credit_score: int) -> CallToolResult:
        """Assess credit risk based on credit score."""
        try:
            risk_assessment = _assess_credit_risk(credit_score)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(risk_assessment))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def assess_loan_amount_risk(
        monthly_income: float,
        loan_amount: float,
    ) -> CallToolResult:
        """Assess risk based on loan amount relative to income."""
        try:
            risk = _assess_loan_amount_risk(monthly_income, loan_amount)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(risk))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def detect_anomalies(application_data: str) -> CallToolResult:
        """Detect anomalies in loan application."""
        try:
            app_dict = json.loads(application_data)
            anomalies = _detect_anomalies(app_dict)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(anomalies))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    return server


def _calculate_financial_metrics(
    monthly_income: float,
    monthly_debt: float,
    loan_amount: float,
    tenure_months: int,
) -> dict:
    """Calculate financial metrics."""
    if monthly_income <= 0:
        monthly_income = 1  # Avoid division by zero

    # Calculate estimated monthly EMI (simple approximation)
    monthly_rate = 0.08 / 12  # Assume 8% annual interest
    if tenure_months > 0:
        emi = (loan_amount * monthly_rate * ((1 + monthly_rate) ** tenure_months)) / (
            ((1 + monthly_rate) ** tenure_months) - 1
        )
    else:
        emi = 0

    total_monthly_debt = monthly_debt + emi
    dti_ratio = min(total_monthly_debt / monthly_income, 1.0)
    debt_coverage_ratio = monthly_income / total_monthly_debt if total_monthly_debt > 0 else float("inf")

    return {
        "monthly_income": monthly_income,
        "monthly_debt": monthly_debt,
        "estimated_emi": round(emi, 2),
        "total_monthly_debt": round(total_monthly_debt, 2),
        "debt_to_income_ratio": round(dti_ratio, 3),
        "debt_coverage_ratio": round(min(debt_coverage_ratio, 10), 2),
        "loan_amount": loan_amount,
        "tenure_months": tenure_months,
    }


def _assess_credit_risk(credit_score: int) -> dict:
    """Assess credit risk based on credit score."""
    if credit_score >= 750:
        risk_level = "low"
        risk_score = 20
        description = "Excellent credit history"
    elif credit_score >= 700:
        risk_level = "low"
        risk_score = 30
        description = "Good credit history"
    elif credit_score >= 650:
        risk_level = "medium"
        risk_score = 55
        description = "Fair credit history"
    elif credit_score >= 600:
        risk_level = "high"
        risk_score = 75
        description = "Poor credit history"
    else:
        risk_level = "high"
        risk_score = 95
        description = "Very poor credit history"

    return {
        "credit_score": credit_score,
        "credit_risk_level": risk_level,
        "credit_risk_score": risk_score,
        "description": description,
    }


def _assess_loan_amount_risk(monthly_income: float, loan_amount: float) -> dict:
    """Assess loan amount risk."""
    loan_to_income = loan_amount / (monthly_income * 12) if monthly_income > 0 else float("inf")

    if loan_to_income <= 2:
        risk_level = "low"
        risk_score = 20
    elif loan_to_income <= 4:
        risk_level = "medium"
        risk_score = 55
    elif loan_to_income <= 6:
        risk_level = "high"
        risk_score = 75
    else:
        risk_level = "high"
        risk_score = 95

    return {
        "loan_amount": loan_amount,
        "loan_to_income_ratio": round(loan_to_income, 2),
        "loan_amount_risk_level": risk_level,
        "loan_amount_risk_score": risk_score,
    }


def _detect_anomalies(application_data: dict) -> dict:
    """Detect anomalies in application data."""
    anomalies = []

    # Check for unusual age
    age = application_data.get("age", 0)
    if age < 21:
        anomalies.append("Applicant age below 21")
    elif age > 75:
        anomalies.append("Applicant age above 75")

    # Check for very high loan amount
    loan_amount = application_data.get("loan_amount", 0)
    income = application_data.get("income", 1)
    if loan_amount > income * 10:
        anomalies.append("Loan amount exceeds 10x annual income")

    # Check for high existing liabilities
    liabilities = application_data.get("existing_liabilities", 0)
    if liabilities > income:
        anomalies.append("Existing liabilities exceed annual income")

    # Check for unemployment with high loan request
    employment_type = application_data.get("employment_type", "").lower()
    if employment_type == "unemployed" and loan_amount > 0:
        anomalies.append("Unemployed applicant requesting loan")

    return {
        "anomalies_detected": anomalies,
        "anomaly_count": len(anomalies),
        "risk_level": "high" if len(anomalies) > 2 else "medium" if len(anomalies) > 0 else "low",
    }


if __name__ == "__main__":
    import asyncio

    async def main():
        server = create_risk_rules_db_server()
        print("Risk Rules DB MCP Server created successfully")

    asyncio.run(main())
