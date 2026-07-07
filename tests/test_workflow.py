"""Tests for the LangGraph workflow orchestration."""
import asyncio
import pytest
from orchestration.workflow_graph import LoanApprovalOrchestrator
from orchestration.state import WorkflowState, LoanApplication
from config import get_settings


@pytest.fixture
def orchestrator():
    """Create orchestrator instance for testing."""
    settings = get_settings()
    return LoanApprovalOrchestrator(
        api_key=settings.anthropic_api_key,
        model=settings.llm_model,
    )


@pytest.fixture
def sample_application():
    """Sample loan application data."""
    return {
        "applicant_id": "TEST001",
        "age": 35,
        "income": 60000,
        "employment_type": "salaried",
        "credit_score": 720,
        "loan_amount": 150000,
        "tenure_months": 60,
        "existing_liabilities": 20000,
        "location": "New York",
    }


def test_workflow_state_creation(orchestrator, sample_application):
    """Test workflow state creation."""
    state = orchestrator.create_workflow_state(sample_application)

    assert state.application.applicant_id == "TEST001"
    assert state.application.age == 35
    assert state.application.income == 60000
    assert state.status == "initialized"
    assert len(state.audit_trail) > 0


def test_application_validation_valid(orchestrator, sample_application):
    """Test validation of valid application."""
    state = orchestrator.create_workflow_state(sample_application)
    state = orchestrator.validate_application(state)

    assert state.validation_result["is_valid"] is True
    assert len(state.validation_result["errors"]) == 0


def test_application_validation_invalid_age(orchestrator):
    """Test validation with invalid age."""
    app_data = {
        "applicant_id": "TEST002",
        "age": 200,  # Invalid
        "income": 60000,
        "employment_type": "salaried",
        "credit_score": 720,
        "loan_amount": 150000,
        "tenure_months": 60,
        "existing_liabilities": 20000,
        "location": "New York",
    }

    state = orchestrator.create_workflow_state(app_data)
    state = orchestrator.validate_application(state)

    assert state.validation_result["is_valid"] is False
    assert len(state.validation_result["errors"]) > 0


def test_application_validation_invalid_credit_score(orchestrator):
    """Test validation with invalid credit score."""
    app_data = {
        "applicant_id": "TEST003",
        "age": 35,
        "income": 60000,
        "employment_type": "salaried",
        "credit_score": 900,  # Invalid (max 850)
        "loan_amount": 150000,
        "tenure_months": 60,
        "existing_liabilities": 20000,
        "location": "New York",
    }

    state = orchestrator.create_workflow_state(app_data)
    state = orchestrator.validate_application(state)

    assert state.validation_result["is_valid"] is False


@pytest.mark.asyncio
async def test_full_workflow_execution(orchestrator, sample_application):
    """Test complete workflow execution."""
    state = await orchestrator.process_application(sample_application)

    assert state.status == "completed"
    assert state.final_decision is not None
    assert state.final_decision in ["Approve", "Reject", "Review"]
    assert state.risk_score is not None
    assert state.confidence_level is not None
    assert state.case_id is not None


@pytest.mark.asyncio
async def test_high_risk_application(orchestrator):
    """Test workflow with high-risk application."""
    app_data = {
        "applicant_id": "TEST_HIGHRISK",
        "age": 25,
        "income": 20000,  # Low income
        "employment_type": "contract",
        "credit_score": 550,  # Poor credit
        "loan_amount": 200000,  # High loan
        "tenure_months": 60,
        "existing_liabilities": 50000,  # High liabilities
        "location": "Unknown",
    }

    state = await orchestrator.process_application(app_data)

    assert state.status == "completed"
    assert state.risk_score > 50  # Higher risk
    # Decision may be Reject or Review depending on exact calculations


@pytest.mark.asyncio
async def test_low_risk_application(orchestrator):
    """Test workflow with low-risk application."""
    app_data = {
        "applicant_id": "TEST_LOWRISK",
        "age": 40,
        "income": 120000,  # High income
        "employment_type": "salaried",
        "credit_score": 800,  # Excellent credit
        "loan_amount": 100000,  # Reasonable loan
        "tenure_months": 60,
        "existing_liabilities": 5000,  # Low liabilities
        "location": "New York",
    }

    state = await orchestrator.process_application(app_data)

    assert state.status == "completed"
    assert state.risk_score < 50  # Lower risk


def test_audit_trail_tracking(orchestrator, sample_application):
    """Test that audit trail is properly tracked."""
    state = orchestrator.create_workflow_state(sample_application)
    initial_entries = len(state.audit_trail)

    state = orchestrator.validate_application(state)
    assert len(state.audit_trail) > initial_entries

    state.add_audit_entry("test_event", {"test_key": "test_value"})
    assert len(state.audit_trail) > initial_entries + 1


def test_error_handling(orchestrator, sample_application):
    """Test error handling in workflow."""
    state = orchestrator.create_workflow_state(sample_application)

    # Add an error
    state.add_error("Test error message")

    assert len(state.errors) > 0
    assert "Test error message" in state.errors


def test_state_to_dict(orchestrator, sample_application):
    """Test state conversion to dictionary."""
    state = orchestrator.create_workflow_state(sample_application)
    state.final_decision = "Approve"
    state.risk_score = 35
    state.confidence_level = 0.85

    state_dict = state.to_dict()

    assert "application_id" in state_dict
    assert "applicant_id" in state_dict
    assert state_dict["final_decision"] == "Approve"
    assert state_dict["risk_score"] == 35
    assert state_dict["confidence_level"] == 0.85


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
