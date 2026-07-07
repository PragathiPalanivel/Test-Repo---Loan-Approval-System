"""API request and response models."""
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


class LoanApplicationRequest(BaseModel):
    """Loan application submission request."""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=120, description="Applicant age")
    income: float = Field(..., gt=0, description="Annual income in currency units")
    employment_type: str = Field(
        ...,
        description="Type of employment (salaried, self_employed, contract, seasonal)",
    )
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    existing_liabilities: float = Field(
        default=0,
        ge=0,
        description="Total existing liabilities/debts",
    )
    location: str = Field(default="", description="Applicant location")

    class Config:
        json_schema_extra = {
            "example": {
                "applicant_id": "APPL001",
                "age": 35,
                "income": 60000,
                "employment_type": "salaried",
                "credit_score": 720,
                "loan_amount": 150000,
                "tenure_months": 60,
                "existing_liabilities": 20000,
                "location": "New York",
            }
        }


class DecisionResponse(BaseModel):
    """Loan decision response."""

    application_id: str
    applicant_id: str
    decision: str = Field(..., description="Approve, Reject, or Review")
    risk_score: float = Field(..., ge=0, le=100, description="Overall risk score")
    confidence_level: float = Field(
        ...,
        ge=0,
        le=1,
        description="Confidence in decision (0-1)",
    )
    case_id: str = Field(..., description="Unique case identifier")
    explanation: str = Field(..., description="Decision explanation")
    key_factors: List[str] = Field(default_factory=list, description="Key decision factors")
    timestamp: str = Field(..., description="Decision timestamp in ISO format")


class ApplicationStatusResponse(BaseModel):
    """Application status response."""

    application_id: str
    status: str = Field(..., description="Processing status")
    decision: Optional[str] = None
    confidence_level: Optional[float] = None
    timestamp: str = Field(..., description="Last update timestamp")


class DetailedDecisionResponse(BaseModel):
    """Detailed decision with full reasoning."""

    application_id: str
    applicant_id: str
    decision: str
    risk_score: float
    confidence_level: float
    case_id: str
    explanation: str
    key_factors: List[str]
    applicant_profile: Optional[Dict[str, Any]] = None
    financial_risk: Optional[Dict[str, Any]] = None
    compliance_details: Optional[Dict[str, Any]] = None
    timestamp: str


class AuditTrailEntry(BaseModel):
    """Audit trail entry."""

    timestamp: str
    event_type: str
    details: Dict[str, Any]


class AuditTrailResponse(BaseModel):
    """Audit trail response."""

    application_id: str
    audit_trail: List[AuditTrailEntry]
    total_entries: int


class ErrorResponse(BaseModel):
    """Error response."""

    error: str = Field(..., description="Error message")
    details: Optional[str] = None
    code: Optional[str] = None
