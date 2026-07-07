"""Streamlit chatbot UI for loan approval system."""
import streamlit as st
import requests
import json
from datetime import datetime
import time
import os

# Page configuration
st.set_page_config(
    page_title="Loan Approval System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown("""
    <style>
        .result-box {
            padding: 20px;
            border-radius: 10px;
            margin: 10px 0;
            border-left: 5px solid #1f77b4;
        }
        .approved {
            background-color: #d4edda;
            border-left-color: #28a745;
        }
        .rejected {
            background-color: #f8d7da;
            border-left-color: #dc3545;
        }
        .review {
            background-color: #fff3cd;
            border-left-color: #ffc107;
        }
    </style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"
LOGS_DIR = "application_logs"

# Create logs directory if it doesn't exist
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)


def initialize_session_state():
    """Initialize Streamlit session state."""
    if "applications" not in st.session_state:
        st.session_state.applications = []
    if "current_decision" not in st.session_state:
        st.session_state.current_decision = None
    if "show_audit_trail" not in st.session_state:
        st.session_state.show_audit_trail = False
    if "application_logs" not in st.session_state:
        st.session_state.application_logs = []
        # Load existing logs
        st.session_state.application_logs = load_all_logs()


def get_decision_color(decision: str) -> str:
    """Get color for decision display."""
    if decision == "Approve":
        return "🟢"
    elif decision == "Reject":
        return "🔴"
    else:
        return "🟡"


def format_decision_display(decision_data: dict) -> str:
    """Format decision for display."""
    color = get_decision_color(decision_data.get("decision", ""))
    decision = decision_data.get("decision", "Pending")
    confidence = decision_data.get("confidence_level", 0) * 100
    risk_score = decision_data.get("risk_score", 0)

    return f"""
    {color} **{decision}**

    - Confidence Level: {confidence:.1f}%
    - Risk Score: {risk_score:.0f}/100
    - Case ID: {decision_data.get('case_id', 'N/A')}
    - Decision Time: {decision_data.get('timestamp', 'N/A')}
    """


def submit_application(form_data: dict):
    """Submit application to API."""
    with st.spinner("🔄 Processing your application..."):
        try:
            response = requests.post(
                f"{API_BASE_URL}/apply",
                json=form_data,
                timeout=300,
            )
            if response.status_code == 200:
                decision = response.json()
                st.session_state.current_decision = decision
                st.session_state.applications.append(decision)
                log_application(form_data, decision=decision)
                return decision
            else:
                error_msg = response.json().get('detail', 'Unknown error')
                log_application(form_data, error=error_msg)
                st.error(f"Error: {error_msg}")
                return None
        except requests.exceptions.ConnectionError as e:
            error_msg = "Cannot connect to API server. Is it running on localhost:8000?"
            log_application(form_data, error=error_msg)
            st.error(f"❌ {error_msg}")
            return None
        except Exception as e:
            error_msg = str(e)
            log_application(form_data, error=error_msg)
            st.error(f"❌ Error: {error_msg}")
            return None


def fetch_application_details(application_id: str):
    """Fetch detailed application information."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/details/{application_id}",
            timeout=30,
        )
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        st.error(f"Error fetching details: {str(e)}")
        return None


def fetch_audit_trail(application_id: str):
    """Fetch audit trail for application."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/audit-trail/{application_id}",
            timeout=30,
        )
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        st.error(f"Error fetching audit trail: {str(e)}")
        return None


def log_application(form_data: dict, decision: dict = None, error: str = None):
    """Log application submission (success or error)."""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "applicant_id": form_data.get("applicant_id", "N/A"),
        "status": "success" if decision else "error",
        "form_data": form_data,
        "decision": decision,
        "error": error,
    }

    st.session_state.application_logs.append(log_entry)

    # Save to file
    log_file = os.path.join(LOGS_DIR, f"applications_{datetime.now().strftime('%Y%m%d')}.json")
    try:
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                logs = json.load(f)
        else:
            logs = []

        logs.append(log_entry)

        with open(log_file, "w") as f:
            json.dump(logs, f, indent=2, default=str)
    except Exception as e:
        st.warning(f"Could not save log file: {str(e)}")


def load_all_logs():
    """Load all log files."""
    all_logs = []
    if os.path.exists(LOGS_DIR):
        for file in sorted(os.listdir(LOGS_DIR)):
            if file.endswith(".json"):
                try:
                    with open(os.path.join(LOGS_DIR, file), "r") as f:
                        logs = json.load(f)
                        all_logs.extend(logs)
                except Exception as e:
                    st.warning(f"Could not load {file}: {str(e)}")
    return all_logs


def get_logs_json():
    """Get all logs as formatted JSON."""
    logs_summary = {
        "generated_at": datetime.now().isoformat(),
        "total_applications": len(st.session_state.application_logs),
        "success_count": sum(1 for log in st.session_state.application_logs if log["status"] == "success"),
        "error_count": sum(1 for log in st.session_state.application_logs if log["status"] == "error"),
        "applications": st.session_state.application_logs,
    }
    return logs_summary


def build_five_liner(decision_data: dict) -> list[str]:
    """Build a 5-line structured summary from a decision object."""
    decision     = decision_data.get("decision", "Pending")
    risk_score   = decision_data.get("risk_score", 0)
    confidence   = decision_data.get("confidence_level", 0) * 100
    factors      = decision_data.get("key_factors") or []
    case_id      = decision_data.get("case_id", "N/A")
    applicant_id = decision_data.get("applicant_id", "N/A")

    # Line 1 – Decision verdict
    verdict_map = {
        "Approve": "✅ Application APPROVED — all eligibility criteria have been met.",
        "Reject":  "❌ Application REJECTED — one or more critical thresholds were not met.",
        "Review":  "⏳ Application flagged for MANUAL REVIEW — borderline metrics require human assessment.",
    }
    line1 = verdict_map.get(decision, f"Decision: {decision}")

    # Line 2 – Risk score interpretation
    if risk_score < 30:
        risk_label = "Low risk"
    elif risk_score < 60:
        risk_label = "Moderate risk"
    else:
        risk_label = "High risk"
    line2 = f"📊 Risk Score: {risk_score:.0f}/100 ({risk_label}) — Confidence in this decision: {confidence:.0f}%."

    # Line 3 – Top key factor (or generic message)
    top_factor = factors[0] if factors else "No additional factors recorded."
    line3 = f"🔍 Primary Factor: {top_factor}"

    # Line 4 – Secondary factor or additional context
    secondary_factor = factors[1] if len(factors) > 1 else "No secondary factors recorded."
    line4 = f"📌 Secondary Factor: {secondary_factor}"

    # Line 5 – Next steps based on outcome
    next_step_map = {
        "Approve": f"🚀 Next Step: Proceed to loan agreement and disbursement. Reference Case ID: {case_id}.",
        "Reject":  f"📞 Next Step: Applicant {applicant_id} may reapply after improving credit score or reducing liabilities.",
        "Review":  f"👤 Next Step: A loan officer will contact applicant {applicant_id} for additional verification (Case ID: {case_id}).",
    }
    line5 = next_step_map.get(decision, f"Reference Case ID: {case_id}.")

    return [line1, line2, line3, line4, line5]


def main():
    """Main Streamlit application."""
    initialize_session_state()

    # Sidebar
    with st.sidebar:
        st.title("🏦 Loan Approval System")
        st.markdown("---")

        page = st.radio(
            "Navigation",
            options=["New Application", "Application History", "Statistics"],
            index=0,
        )

    # Main content
    if page == "New Application":
        st.title("📋 Loan Application Form")
        st.markdown(
            "Submit your loan application for instant analysis by our Multi-Agent AI system."
        )
        st.markdown("---")

        with st.form("loan_application_form", clear_on_submit=False):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### Applicant Information")
                applicant_id = st.text_input(
                    "Applicant ID",
                    placeholder="e.g., APPL001",
                    help="Unique identifier for the applicant",
                )
                age = st.number_input(
                    "Age (years)",
                    min_value=18,
                    max_value=120,
                    value=35,
                    step=1,
                )
                income = st.number_input(
                    "Annual Income ($)",
                    min_value=10000,
                    max_value=10000000,
                    value=60000,
                    step=5000,
                )
                employment_type = st.selectbox(
                    "Employment Type",
                    options=["salaried", "self_employed", "contract", "seasonal"],
                    index=0,
                )

            with col2:
                st.markdown("### Loan Details")
                credit_score = st.number_input(
                    "Credit Score",
                    min_value=300,
                    max_value=850,
                    value=720,
                    step=10,
                )
                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=1000,
                    max_value=10000000,
                    value=150000,
                    step=10000,
                )
                tenure_months = st.number_input(
                    "Tenure (months)",
                    min_value=1,
                    max_value=360,
                    value=60,
                    step=1,
                )
                existing_liabilities = st.number_input(
                    "Existing Liabilities ($)",
                    min_value=0,
                    max_value=10000000,
                    value=20000,
                    step=5000,
                )

            location = st.text_input(
                "Location",
                placeholder="e.g., New York",
                value="New York",
            )

            st.markdown("---")

            submitted = st.form_submit_button(
                "🚀 Submit Application",
                use_container_width=True,
            )

        # Download button OUTSIDE form
        if st.session_state.application_logs:
            col_download1, col_download2 = st.columns([3, 1])
            with col_download2:
                logs_json = json.dumps(get_logs_json(), indent=2, default=str)
                st.download_button(
                    label="📥 Download JSON",
                    data=logs_json,
                    file_name=f"application_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True,
                )

        if submitted:
            if not applicant_id:
                st.error("Please enter an Applicant ID")
            else:
                form_data = {
                    "applicant_id": applicant_id,
                    "age": age,
                    "income": income,
                    "employment_type": employment_type,
                    "credit_score": credit_score,
                    "loan_amount": loan_amount,
                    "tenure_months": tenure_months,
                    "existing_liabilities": existing_liabilities,
                    "location": location,
                }

                decision = submit_application(form_data)

                if decision:
                    st.markdown("---")
                    st.markdown("## 📊 Decision Result")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        decision_text = decision.get("decision", "Pending")
                        if decision_text == "Approve":
                            st.metric("Decision", decision_text, delta="✅")
                        elif decision_text == "Reject":
                            st.metric("Decision", decision_text, delta="❌")
                        else:
                            st.metric("Decision", decision_text, delta="⏳")

                    with col2:
                        st.metric(
                            "Risk Score",
                            f"{decision.get('risk_score', 0):.0f}",
                            f"Confidence: {decision.get('confidence_level', 0) * 100:.1f}%",
                        )

                    with col3:
                        st.metric("Case ID", decision.get("case_id", "N/A")[:12] + "...")

                    with st.expander("📝 Decision Explanation", expanded=True):
                        for line in build_five_liner(decision):
                            st.markdown(line)
                        st.markdown("---")
                        st.write(decision.get("explanation", "No explanation available"))

                    if decision.get("key_factors"):
                        with st.expander("🔍 Key Decision Factors"):
                            for i, factor in enumerate(decision.get("key_factors", []), 1):
                                st.write(f"{i}. {factor}")

                    with st.expander("📋 Application Details"):
                        st.json(
                            {
                                "application_id": decision.get("application_id"),
                                "applicant_id": decision.get("applicant_id"),
                                "timestamp": decision.get("timestamp"),
                            }
                        )

    elif page == "Application History":
        st.title("📚 Application History")
        st.markdown(
            "View your submitted applications and their status."
        )
        st.markdown("---")

        if st.session_state.applications:
            for i, app in enumerate(st.session_state.applications, 1):
                with st.container(border=True):
                    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

                    with col1:
                        st.write(
                            f"**Application ID:** {app.get('application_id', 'N/A')}"
                        )
                        st.write(
                            f"**Applicant ID:** {app.get('applicant_id', 'N/A')}"
                        )

                    with col2:
                        decision = app.get("decision", "Pending")
                        color = get_decision_color(decision)
                        st.write(f"**Decision:** {color} {decision}")

                    with col3:
                        st.write(
                            f"**Risk Score:** {app.get('risk_score', 0):.0f}/100"
                        )
                        st.write(
                            f"**Confidence:** {app.get('confidence_level', 0) * 100:.1f}%"
                        )

                    with col4:
                        if st.button("View Details", key=f"details_{i}"):
                            st.session_state[f"show_details_{i}"] = True

                # Render details OUTSIDE the column block so they span full width
                if st.session_state.get(f"show_details_{i}"):
                    with st.expander("📝 Decision Explanation", expanded=True):
                        for line in build_five_liner(app):
                            st.markdown(line)
                        st.markdown("---")
                        st.write(app.get("explanation", "No explanation available"))

                    if app.get("key_factors"):
                        with st.expander("🔍 Key Decision Factors"):
                            for j, factor in enumerate(app.get("key_factors", []), 1):
                                st.write(f"{j}. {factor}")

                    with st.expander("📋 Application Details"):
                        st.json({
                            "application_id": app.get("application_id"),
                            "applicant_id":   app.get("applicant_id"),
                            "case_id":        app.get("case_id"),
                            "risk_score":     app.get("risk_score"),
                            "confidence":     f"{app.get('confidence_level', 0) * 100:.1f}%",
                            "timestamp":      app.get("timestamp"),
                        })
        else:
            st.info("No applications submitted yet. Go to 'New Application' to start.")

    elif page == "Statistics":
        st.title("📈 System Statistics")
        st.markdown("Overall system performance and insights.")
        st.markdown("---")

        try:
            response = requests.get(f"{API_BASE_URL}/statistics")
            if response.status_code == 200:
                stats = response.json()

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric(
                        "Total Applications",
                        stats.get("total_applications", 0),
                    )
                with col2:
                    st.metric(
                        "Average Risk Score",
                        f"{stats.get('average_risk_score', 0):.1f}",
                    )
                with col3:
                    st.metric(
                        "Average Confidence",
                        f"{stats.get('average_confidence_level', 0) * 100:.1f}%",
                    )
                with col4:
                    total_decisions = sum(
                        stats.get("decisions", {}).values()
                    )
                    st.metric("Total Decisions", total_decisions)

                st.markdown("---")
                st.markdown("### Decision Distribution")
                decisions = stats.get("decisions", {})
                if decisions:
                    st.bar_chart(decisions)
                else:
                    st.info("No decisions to display yet.")
            else:
                st.error("Could not fetch statistics")
        except Exception as e:
            st.error(f"Error loading statistics: {str(e)}")

    # Footer
    st.markdown("---")
    st.markdown(
        "🏦 **Multi-Agent Agentic AI Loan Approval System** | Powered by Claude & LangGraph"
    )


if __name__ == "__main__":
    main()
