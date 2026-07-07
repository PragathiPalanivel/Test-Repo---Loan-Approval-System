"""FastAPI microservice for loan approval system."""
import asyncio
import os
import sys
from contextlib import asynccontextmanager
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging

from config import get_settings
from api.models import (
    LoanApplicationRequest,
    DecisionResponse,
    ApplicationStatusResponse,
    DetailedDecisionResponse,
    AuditTrailResponse,
    AuditTrailEntry,
    ErrorResponse,
)
from api.database import (
    init_database,
    save_application_result,
    get_application_by_id,
    get_applications_by_applicant,
    get_all_applications,
    get_statistics,
)
from orchestration.workflow_graph import LoanApprovalOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
orchestrator: Optional[LoanApprovalOrchestrator] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    global orchestrator
    logger.info("Initializing FastAPI application")
    init_database()
    orchestrator = LoanApprovalOrchestrator(
        api_key=settings.anthropic_api_key,
        model=settings.llm_model,
    )
    logger.info("Application ready")

    yield

    # Shutdown
    logger.info("Shutting down application")


app = FastAPI(
    title="Loan Approval System API",
    description="Multi-Agent Agentic AI for Loan Approval",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/apply", response_model=DecisionResponse)
async def submit_application(request: LoanApplicationRequest) -> DecisionResponse:
    """Submit a new loan application for processing."""
    try:
        if not orchestrator:
            raise HTTPException(status_code=503, detail="System not ready")

        logger.info(f"Processing application for {request.applicant_id}")

        # Process application through orchestrator
        state = await orchestrator.process_application(request.model_dump())

        # Save result
        save_application_result(state)

        if state.errors:
            logger.warning(f"Application processing completed with errors: {state.errors}")

        # Build response
        response = DecisionResponse(
            application_id=state.application.application_id,
            applicant_id=state.application.applicant_id,
            decision=state.final_decision or "Review",
            risk_score=state.risk_score or 50,
            confidence_level=state.confidence_level or 0.5,
            case_id=state.case_id or "",
            explanation=state.decision_output.get("explanation", "Decision pending")
            if state.decision_output
            else "Decision pending",
            key_factors=state.decision_output.get("key_decision_factors", [])
            if state.decision_output
            else [],
            timestamp=state.end_time or state.start_time,
        )

        logger.info(f"Application {state.application.application_id} processed: {response.decision}")
        return response

    except Exception as e:
        logger.error(f"Error processing application: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Error processing application: {str(e)}",
        )


@app.get("/status/{application_id}", response_model=ApplicationStatusResponse)
async def get_application_status(application_id: str) -> ApplicationStatusResponse:
    """Get the status of a submitted application."""
    app_record = get_application_by_id(application_id)

    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")

    return ApplicationStatusResponse(
        application_id=application_id,
        status=app_record["status"],
        decision=app_record["final_decision"],
        confidence_level=app_record["confidence_level"],
        timestamp=app_record["updated_at"],
    )


@app.get("/details/{application_id}", response_model=DetailedDecisionResponse)
async def get_application_details(application_id: str) -> DetailedDecisionResponse:
    """Get detailed decision information for an application."""
    app_record = get_application_by_id(application_id)

    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")

    return DetailedDecisionResponse(
        application_id=application_id,
        applicant_id=app_record["applicant_id"],
        decision=app_record["final_decision"] or "Pending",
        risk_score=app_record["risk_score"] or 0,
        confidence_level=app_record["confidence_level"] or 0,
        case_id=app_record["case_id"] or "",
        explanation="See key factors and details above",
        key_factors=[],
        applicant_profile=app_record["agent_outputs"].get("applicant_profile"),
        financial_risk=app_record["agent_outputs"].get("financial_risk"),
        compliance_details=app_record["agent_outputs"].get("compliance_output"),
        timestamp=app_record["updated_at"],
    )


@app.get("/audit-trail/{application_id}", response_model=AuditTrailResponse)
async def get_audit_trail(application_id: str) -> AuditTrailResponse:
    """Get the complete audit trail for an application."""
    app_record = get_application_by_id(application_id)

    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")

    audit_entries = [
        AuditTrailEntry(
            timestamp=entry["timestamp"],
            event_type=entry["type"],
            details=entry.get("details", {}),
        )
        for entry in app_record["audit_trail"]
    ]

    return AuditTrailResponse(
        application_id=application_id,
        audit_trail=audit_entries,
        total_entries=len(audit_entries),
    )


@app.get("/applicant/{applicant_id}")
async def get_applicant_applications(applicant_id: str):
    """Get all applications for an applicant."""
    applications = get_applications_by_applicant(applicant_id)

    if not applications:
        raise HTTPException(status_code=404, detail="No applications found for applicant")

    return {
        "applicant_id": applicant_id,
        "total_applications": len(applications),
        "applications": [
            {
                "application_id": app["application_id"],
                "status": app["status"],
                "decision": app["final_decision"],
                "created_at": app["created_at"],
            }
            for app in applications
        ],
    }


@app.get("/statistics")
async def get_system_statistics():
    """Get system statistics."""
    stats = get_statistics()
    return stats


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Loan Approval System API",
        "version": "1.0.0",
    }


@app.get("/", tags=["Info"])
async def root():
    """API root endpoint with documentation links."""
    return {
        "service": "Multi-Agent Loan Approval System",
        "version": "1.0.0",
        "endpoints": {
            "apply": "POST /apply - Submit new application",
            "status": "GET /status/{application_id} - Check application status",
            "details": "GET /details/{application_id} - Get detailed decision",
            "audit": "GET /audit-trail/{application_id} - Get audit trail",
            "applicant": "GET /applicant/{applicant_id} - Get all applications for applicant",
            "stats": "GET /statistics - System statistics",
            "health": "GET /health - Health check",
            "docs": "/docs - Interactive API documentation",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
    )
