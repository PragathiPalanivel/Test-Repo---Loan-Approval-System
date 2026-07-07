"""Shared utility functions."""
import json
import uuid
from datetime import datetime
from typing import Any, Dict


def generate_application_id() -> str:
    """Generate a unique application ID."""
    return f"APP-{uuid.uuid4().hex[:12].upper()}"


def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.utcnow().isoformat() + "Z"


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """Extract JSON from LLM response text."""
    try:
        # Try direct JSON parsing first
        return json.loads(text)
    except json.JSONDecodeError:
        # Try to find JSON block in text
        start_idx = text.find("{")
        end_idx = text.rfind("}") + 1
        if start_idx != -1 and end_idx > start_idx:
            try:
                return json.loads(text[start_idx:end_idx])
            except json.JSONDecodeError:
                pass

    # Fallback: return structured error response
    return {"error": "Failed to parse response", "raw_text": text[:500]}


def calculate_debt_to_income_ratio(
    monthly_debt: float,
    monthly_income: float
) -> float:
    """Calculate debt-to-income ratio."""
    if monthly_income == 0:
        return 1.0  # Treat as 100% if no income
    return min(monthly_debt / monthly_income, 1.0)


def get_credit_risk_level(credit_score: int) -> str:
    """Classify credit score into risk level."""
    if credit_score >= 750:
        return "low"
    elif credit_score >= 650:
        return "medium"
    else:
        return "high"


def get_confidence_color(confidence: float) -> str:
    """Map confidence level to color."""
    if confidence >= 0.8:
        return "green"
    elif confidence >= 0.6:
        return "yellow"
    else:
        return "red"


def get_decision_color(decision: str) -> str:
    """Map decision to color."""
    decision_lower = decision.lower()
    if decision_lower == "approve":
        return "green"
    elif decision_lower == "reject":
        return "red"
    else:
        return "orange"  # Review
