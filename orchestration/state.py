"""State management models for the loan approval workflow."""
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class LoanApplication:
    """Loan application data structure."""

    application_id: str
    applicant_id: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: float
    location: str
    application_timestamp: str


@dataclass
class WorkflowState:
    """State management for loan approval workflow."""

    # Input
    application: LoanApplication

    # Agent outputs
    applicant_profile: Optional[Dict[str, Any]] = None
    financial_risk: Optional[Dict[str, Any]] = None
    decision_output: Optional[Dict[str, Any]] = None
    compliance_output: Optional[Dict[str, Any]] = None

    # Intermediate results
    validation_result: Optional[Dict[str, Any]] = None
    completeness_check: Optional[Dict[str, Any]] = None
    anomalies: Optional[Dict[str, Any]] = None

    # Final decision
    final_decision: Optional[str] = None
    risk_score: Optional[float] = None
    confidence_level: Optional[float] = None
    case_id: Optional[str] = None

    # Audit trail
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    # Metadata
    start_time: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    end_time: Optional[str] = None
    status: str = "initialized"

    def add_error(self, error: str):
        """Add an error to the trail."""
        self.errors.append(error)
        self.audit_trail.append(
            {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "type": "error",
                "message": error,
            }
        )

    def add_audit_entry(self, event_type: str, details: Dict[str, Any]):
        """Add an entry to the audit trail."""
        self.audit_trail.append(
            {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "type": event_type,
                "details": details,
            }
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary."""
        return {
            "application_id": self.application.application_id,
            "applicant_id": self.application.applicant_id,
            "final_decision": self.final_decision,
            "risk_score": self.risk_score,
            "confidence_level": self.confidence_level,
            "case_id": self.case_id,
            "status": self.status,
            "audit_trail": self.audit_trail,
            "errors": self.errors,
        }
