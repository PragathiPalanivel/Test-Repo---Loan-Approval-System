"""MCP Server: Decision Synthesis - Aggregates agent outputs and applies decision rules."""
import json
from mcp.server import Server
from mcp.types import TextContent, CallToolResult
import logging

logger = logging.getLogger(__name__)


def create_decision_synthesis_server() -> Server:
    """Create and configure the Decision Synthesis MCP server."""
    server = Server("decision-synthesis")

    @server.call_tool()
    async def synthesize_decision(
        applicant_profile: str,
        financial_risk: str,
        application_data: str,
    ) -> CallToolResult:
        """Synthesize a decision based on all inputs."""
        try:
            profile = json.loads(applicant_profile)
            risk = json.loads(financial_risk)
            app_data = json.loads(application_data)

            decision = _synthesize_decision(profile, risk, app_data)
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(decision))],
                is_error=False,
            )
        except Exception as e:
            logger.error(f"Error synthesizing decision: {e}")
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def calculate_overall_risk_score(
        credit_risk_score: float,
        loan_amount_risk_score: float,
        dti_ratio: float,
        employment_risk: str,
        anomaly_count: int,
    ) -> CallToolResult:
        """Calculate overall risk score."""
        try:
            risk_score = _calculate_overall_risk_score(
                credit_risk_score,
                loan_amount_risk_score,
                dti_ratio,
                employment_risk,
                anomaly_count,
            )
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps(risk_score))],
                is_error=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=json.dumps({"error": str(e)}))],
                is_error=True,
            )

    @server.call_tool()
    async def check_regulatory_compliance(application_data: str) -> CallToolResult:
        """Check for regulatory compliance flags."""
        try:
            app_data = json.loads(application_data)
            flags = _check_regulatory_compliance(app_data)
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


def _synthesize_decision(profile: dict, risk: dict, app_data: dict) -> dict:
    """Synthesize final decision based on all inputs."""
    # Extract key metrics
    credit_score = app_data.get("credit_score", 600)
    dti_ratio = risk.get("debt_to_income_ratio", 0.5)
    employment_risk = profile.get("employment_risk", "high")
    income_stability = profile.get("income_stability_score", 50)
    anomaly_count = risk.get("anomaly_count", 0)

    # Score components
    credit_score_norm = min(credit_score / 850, 1.0)  # Normalize to 0-1
    dti_score = 1.0 - min(dti_ratio, 1.0)  # Lower DTI is better
    employment_score = {"low": 1.0, "medium": 0.6, "high": 0.2}.get(employment_risk, 0.2)

    # Calculate confidence
    confidence = (
        (credit_score_norm * 0.4) + (dti_score * 0.3) + (employment_score * 0.2) + (income_stability / 100 * 0.1)
    )

    # Apply anomaly penalty
    if anomaly_count > 0:
        confidence *= 1 - (anomaly_count * 0.1)  # 10% penalty per anomaly
    confidence = max(min(confidence, 1.0), 0.0)  # Clamp to 0-1

    # Make decision
    if confidence >= 0.75 and credit_score >= 700 and dti_ratio <= 0.40:
        classification = "Approve"
        explanation = "Strong financial profile with good credit score and manageable debt levels."
    elif confidence < 0.50 or credit_score < 600 or dti_ratio > 0.60:
        classification = "Reject"
        explanation = "Risk assessment indicates unfavorable lending conditions."
    else:
        classification = "Review"
        explanation = "Application requires manual review due to borderline metrics or conflicting signals."

    # Calculate risk score (inverse of confidence)
    risk_score = int((1.0 - confidence) * 100)

    # Identify key factors
    key_factors = _identify_key_factors(credit_score, dti_ratio, employment_risk, income_stability, anomaly_count)

    return {
        "classification": classification,
        "risk_score": risk_score,
        "confidence_level": round(confidence, 3),
        "key_decision_factors": key_factors,
        "explanation": explanation,
        "metrics_summary": {
            "credit_score": credit_score,
            "dti_ratio": round(dti_ratio, 3),
            "employment_risk": employment_risk,
            "income_stability_score": income_stability,
            "anomalies": anomaly_count,
        },
    }


def _calculate_overall_risk_score(
    credit_risk_score: float,
    loan_amount_risk_score: float,
    dti_ratio: float,
    employment_risk: str,
    anomaly_count: int,
) -> dict:
    """Calculate weighted overall risk score."""
    employment_risk_score = {"low": 20, "medium": 55, "high": 85}.get(employment_risk, 85)
    dti_risk_score = min(dti_ratio * 100, 100)

    overall_risk = (
        (credit_risk_score * 0.3)
        + (loan_amount_risk_score * 0.25)
        + (dti_risk_score * 0.25)
        + (employment_risk_score * 0.2)
    )

    # Add anomaly penalty
    overall_risk += min(anomaly_count * 5, 20)
    overall_risk = min(overall_risk, 100)

    return {
        "overall_risk_score": round(overall_risk, 2),
        "risk_level": "low" if overall_risk < 35 else "medium" if overall_risk < 65 else "high",
    }


def _check_regulatory_compliance(app_data: dict) -> dict:
    """Check for regulatory compliance issues."""
    flags = []

    # Age compliance
    age = app_data.get("age", 0)
    if age < 21:
        flags.append("Applicant below legal lending age (21)")
    if age > 75:
        flags.append("Applicant above recommended lending age (75)")

    # Income verification
    income = app_data.get("income", 0)
    if income <= 0:
        flags.append("No verified income")

    # Loan amount compliance
    loan_amount = app_data.get("loan_amount", 0)
    if loan_amount <= 0:
        flags.append("Invalid loan amount")
    if loan_amount > 10000000:  # Arbitrary large threshold
        flags.append("Loan amount requires regulatory approval")

    # Documentation check (mock)
    if not app_data.get("application_timestamp"):
        flags.append("Missing application timestamp")

    return {
        "compliance_flags": flags,
        "is_compliant": len(flags) == 0,
        "flag_count": len(flags),
    }


def _identify_key_factors(credit_score: int, dti_ratio: float, employment_risk: str, income_stability: float, anomaly_count: int) -> list:
    """Identify key factors influencing the decision."""
    factors = []

    # Credit score factor
    if credit_score >= 750:
        factors.append("Excellent credit history (750+)")
    elif credit_score >= 700:
        factors.append("Good credit history (700+)")
    elif credit_score < 600:
        factors.append("Poor credit history (<600)")

    # DTI factor
    if dti_ratio <= 0.35:
        factors.append("Healthy debt-to-income ratio")
    elif dti_ratio >= 0.50:
        factors.append("High debt-to-income ratio")

    # Employment factor
    if employment_risk == "low":
        factors.append("Stable employment")
    elif employment_risk == "high":
        factors.append("Unstable employment situation")

    # Income stability
    if income_stability >= 80:
        factors.append("Strong income stability")
    elif income_stability < 50:
        factors.append("Concerns with income stability")

    # Anomalies
    if anomaly_count > 0:
        factors.append(f"Detected {anomaly_count} anomalies in application")

    return factors[:5]  # Return top 5 factors
