"""Executes MCP tool calls by dispatching to the underlying helper functions.

When Claude returns a tool_use block, workflow_graph calls execute_tool(name, input)
here. Each branch maps to the private helper function inside the relevant MCP server
module — keeping the MCP server definitions as the single source of business logic.
"""
import json
import uuid
from datetime import datetime

from mcp_servers.risk_rules_db import (
    _calculate_financial_metrics,
    _assess_credit_risk,
    _assess_loan_amount_risk,
    _detect_anomalies,
)
from mcp_servers.decision_synthesis import (
    _synthesize_decision,
    _calculate_overall_risk_score,
    _check_regulatory_compliance,
)
from mcp_servers.applicant_db import _analyze_employment


def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Dispatch a tool call to the corresponding MCP helper and return a JSON string."""
    try:
        result = _dispatch(tool_name, tool_input)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e), "tool": tool_name})


def _dispatch(tool_name: str, inp: dict) -> dict:

    # ── ApplicantDB ──────────────────────────────────────────────────────────

    if tool_name == "validate_application_completeness":
        raw = inp["application_data"]
        app_dict = json.loads(raw) if isinstance(raw, str) else raw
        required = [
            "applicant_id", "age", "income", "employment_type", "credit_score",
            "loan_amount", "tenure_months", "existing_liabilities", "location",
        ]
        missing = [f for f in required if f not in app_dict or app_dict[f] is None]
        return {
            "is_complete": len(missing) == 0,
            "missing_fields": missing,
            "completeness_percentage": ((len(required) - len(missing)) / len(required)) * 100,
        }

    if tool_name == "analyze_employment_stability":
        return _analyze_employment(
            inp["employment_type"],
            int(inp.get("years_in_employment", 3)),
        )

    # ── RiskRulesDB ──────────────────────────────────────────────────────────

    if tool_name == "calculate_financial_metrics":
        return _calculate_financial_metrics(
            float(inp["monthly_income"]),
            float(inp["monthly_debt"]),
            float(inp["loan_amount"]),
            int(inp["tenure_months"]),
        )

    if tool_name == "assess_credit_risk":
        return _assess_credit_risk(int(inp["credit_score"]))

    if tool_name == "assess_loan_amount_risk":
        return _assess_loan_amount_risk(
            float(inp["monthly_income"]),
            float(inp["loan_amount"]),
        )

    if tool_name == "detect_anomalies":
        raw = inp["application_data"]
        app_dict = json.loads(raw) if isinstance(raw, str) else raw
        return _detect_anomalies(app_dict)

    # ── DecisionSynthesis ────────────────────────────────────────────────────

    if tool_name == "synthesize_decision":
        profile_raw = inp["applicant_profile"]
        risk_raw = inp["financial_risk"]
        app_raw = inp["application_data"]
        profile = json.loads(profile_raw) if isinstance(profile_raw, str) else profile_raw
        risk = json.loads(risk_raw) if isinstance(risk_raw, str) else risk_raw
        app_data = json.loads(app_raw) if isinstance(app_raw, str) else app_raw
        return _synthesize_decision(profile, risk, app_data)

    if tool_name == "calculate_overall_risk_score":
        return _calculate_overall_risk_score(
            float(inp["credit_risk_score"]),
            float(inp["loan_amount_risk_score"]),
            float(inp["dti_ratio"]),
            inp["employment_risk"],
            int(inp["anomaly_count"]),
        )

    if tool_name == "check_regulatory_compliance":
        raw = inp["application_data"]
        app_dict = json.loads(raw) if isinstance(raw, str) else raw
        return _check_regulatory_compliance(app_dict)

    # ── NotificationSystem ───────────────────────────────────────────────────

    if tool_name == "log_decision":
        case_id = f"CASE-{uuid.uuid4().hex[:12].upper()}"
        return {
            "case_id": case_id,
            "application_id": inp["application_id"],
            "decision": inp["decision"],
            "risk_score": float(inp["risk_score"]),
            "confidence_level": float(inp["confidence_level"]),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "status": "logged",
        }

    if tool_name == "send_notification":
        messages = {
            "Approve": (
                "Congratulations! Your loan application has been approved. "
                "You will receive further details shortly."
            ),
            "Reject": (
                "We regret to inform you that your loan application has been rejected. "
                "Please contact support for more information."
            ),
            "Review": (
                "Your loan application is under review. "
                "We will contact you within 2-3 business days with an update."
            ),
        }
        return {
            "application_id": inp["application_id"],
            "recipient": inp.get("applicant_email", "applicant@example.com"),
            "decision": inp["decision"],
            "sent_at": datetime.utcnow().isoformat() + "Z",
            "status": "sent",
            "message": messages.get(inp["decision"], "Your loan application is being processed."),
        }

    if tool_name == "create_summary":
        raw_factors = inp["key_factors"]
        factors = json.loads(raw_factors) if isinstance(raw_factors, str) else raw_factors
        lines = [f"Decision: {inp['decision']}", f"Risk Score: {inp['risk_score']}/100", "Key Factors:"]
        lines += [f"  {i}. {f}" for i, f in enumerate(factors, 1)]
        return {
            "application_id": inp["application_id"],
            "decision": inp["decision"],
            "risk_score": float(inp["risk_score"]),
            "key_factors": factors,
            "summary_text": "\n".join(lines),
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

    return {"error": f"Unknown tool: {tool_name}"}
