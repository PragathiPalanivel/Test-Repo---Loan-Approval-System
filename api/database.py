"""Database operations for loan applications."""
import json
import sqlite3
from typing import Optional, List, Dict, Any
from pathlib import Path

from orchestration.state import WorkflowState

DB_PATH = Path("data/applications.db")


def init_database():
    """Initialize database with required tables."""
    DB_PATH.parent.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create applications table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id TEXT UNIQUE NOT NULL,
            applicant_id TEXT NOT NULL,
            status TEXT NOT NULL,
            final_decision TEXT,
            risk_score REAL,
            confidence_level REAL,
            case_id TEXT,
            application_data TEXT NOT NULL,
            agent_outputs TEXT,
            audit_trail TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )

    # Create index on application_id
    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_application_id
        ON applications(application_id)
        """
    )

    # Create index on applicant_id
    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_applicant_id
        ON applications(applicant_id)
        """
    )

    conn.commit()
    conn.close()


def save_application_result(state: WorkflowState):
    """Save application and results to database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Prepare data
    app = state.application
    app_id = app.application_id

    application_data = {
        "applicant_id": app.applicant_id,
        "age": app.age,
        "income": app.income,
        "employment_type": app.employment_type,
        "credit_score": app.credit_score,
        "loan_amount": app.loan_amount,
        "tenure_months": app.tenure_months,
        "existing_liabilities": app.existing_liabilities,
        "location": app.location,
        "application_timestamp": app.application_timestamp,
    }

    agent_outputs = {
        "applicant_profile": state.applicant_profile,
        "financial_risk": state.financial_risk,
        "decision_output": state.decision_output,
        "compliance_output": state.compliance_output,
    }

    try:
        cursor.execute(
            """
            INSERT INTO applications (
                application_id, applicant_id, status, final_decision,
                risk_score, confidence_level, case_id,
                application_data, agent_outputs, audit_trail,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                app_id,
                app.applicant_id,
                state.status,
                state.final_decision,
                state.risk_score,
                state.confidence_level,
                state.case_id,
                json.dumps(application_data),
                json.dumps(agent_outputs),
                json.dumps(state.audit_trail),
                state.start_time,
                state.end_time or state.start_time,
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        # Update if exists
        cursor.execute(
            """
            UPDATE applications
            SET status = ?, final_decision = ?, risk_score = ?, confidence_level = ?,
                case_id = ?, agent_outputs = ?, audit_trail = ?, updated_at = ?
            WHERE application_id = ?
            """,
            (
                state.status,
                state.final_decision,
                state.risk_score,
                state.confidence_level,
                state.case_id,
                json.dumps(agent_outputs),
                json.dumps(state.audit_trail),
                state.end_time or state.start_time,
                app_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def get_application_by_id(application_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve application by ID."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM applications WHERE application_id = ?",
            (application_id,),
        )
        row = cursor.fetchone()

        if row:
            result = dict(row)
            result["application_data"] = json.loads(result["application_data"])
            result["agent_outputs"] = json.loads(result["agent_outputs"])
            result["audit_trail"] = json.loads(result["audit_trail"])
            return result
        return None
    finally:
        conn.close()


def get_applications_by_applicant(applicant_id: str) -> List[Dict[str, Any]]:
    """Retrieve all applications for an applicant."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM applications WHERE applicant_id = ? ORDER BY created_at DESC",
            (applicant_id,),
        )
        rows = cursor.fetchall()

        results = []
        for row in rows:
            result = dict(row)
            result["application_data"] = json.loads(result["application_data"])
            result["agent_outputs"] = json.loads(result["agent_outputs"])
            result["audit_trail"] = json.loads(result["audit_trail"])
            results.append(result)
        return results
    finally:
        conn.close()


def get_all_applications(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    """Retrieve all applications with pagination."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM applications ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = cursor.fetchall()

        results = []
        for row in rows:
            result = dict(row)
            result["application_data"] = json.loads(result["application_data"])
            result["agent_outputs"] = json.loads(result["agent_outputs"])
            result["audit_trail"] = json.loads(result["audit_trail"])
            results.append(result)
        return results
    finally:
        conn.close()


def get_statistics() -> Dict[str, Any]:
    """Get statistics about applications."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) as total FROM applications")
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT final_decision, COUNT(*) as count FROM applications WHERE final_decision IS NOT NULL GROUP BY final_decision"
        )
        decisions = {row[0]: row[1] for row in cursor.fetchall()}

        cursor.execute(
            "SELECT AVG(risk_score) as avg_risk, AVG(confidence_level) as avg_confidence FROM applications WHERE final_decision IS NOT NULL"
        )
        row = cursor.fetchone()
        avg_risk = row[0] if row[0] else 0
        avg_confidence = row[1] if row[1] else 0

        return {
            "total_applications": total,
            "decisions": decisions,
            "average_risk_score": round(avg_risk, 2),
            "average_confidence_level": round(avg_confidence, 3),
        }
    finally:
        conn.close()
