"""Anthropic-format tool schemas for all four MCP servers.

These schemas are passed to client.messages.create(tools=...) so that Claude
can call the corresponding MCP helper functions during agent execution.
"""

# ── ApplicantDB Tools ──────────────────────────────────────────────────────────

APPLICANT_DB_TOOLS = [
    {
        "name": "validate_application_completeness",
        "description": (
            "Check whether all required fields are present in the loan application. "
            "Returns completeness percentage and a list of any missing fields."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_data": {
                    "type": "string",
                    "description": "JSON string of the full loan application data.",
                }
            },
            "required": ["application_data"],
        },
    },
    {
        "name": "analyze_employment_stability",
        "description": (
            "Analyze employment stability based on employment type and years in employment. "
            "Returns employment risk level (low/medium/high) and a stability score (0-100)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_id": {
                    "type": "string",
                    "description": "Unique identifier for the applicant.",
                },
                "employment_type": {
                    "type": "string",
                    "description": "Type of employment: salaried, self_employed, contract, or seasonal.",
                },
                "years_in_employment": {
                    "type": "integer",
                    "description": (
                        "Estimated years in current employment. "
                        "Use 3 as a neutral default when exact duration is not available."
                    ),
                },
            },
            "required": ["applicant_id", "employment_type", "years_in_employment"],
        },
    },
]

# ── RiskRulesDB Tools ──────────────────────────────────────────────────────────

RISK_RULES_DB_TOOLS = [
    {
        "name": "calculate_financial_metrics",
        "description": (
            "Calculate key financial metrics: DTI ratio, estimated monthly EMI, "
            "total monthly debt, and debt coverage ratio. "
            "Assumes an 8% annual interest rate for EMI estimation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "monthly_income": {
                    "type": "number",
                    "description": "Applicant's monthly income (annual income / 12).",
                },
                "monthly_debt": {
                    "type": "number",
                    "description": "Existing monthly debt obligations (existing_liabilities / 12).",
                },
                "loan_amount": {
                    "type": "number",
                    "description": "Requested loan amount.",
                },
                "tenure_months": {
                    "type": "integer",
                    "description": "Loan repayment tenure in months.",
                },
            },
            "required": ["monthly_income", "monthly_debt", "loan_amount", "tenure_months"],
        },
    },
    {
        "name": "assess_credit_risk",
        "description": (
            "Assess credit risk level and numeric risk score from the applicant's credit score. "
            "Returns credit_risk_level (low/medium/high) and credit_risk_score (0-100)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "credit_score": {
                    "type": "integer",
                    "description": "Applicant credit score in the range 300-850.",
                }
            },
            "required": ["credit_score"],
        },
    },
    {
        "name": "assess_loan_amount_risk",
        "description": (
            "Assess the risk of the requested loan amount relative to annual income. "
            "Returns loan_to_income_ratio and loan_amount_risk_level (low/medium/high)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "monthly_income": {
                    "type": "number",
                    "description": "Applicant's monthly income.",
                },
                "loan_amount": {
                    "type": "number",
                    "description": "Requested loan amount.",
                },
            },
            "required": ["monthly_income", "loan_amount"],
        },
    },
    {
        "name": "detect_anomalies",
        "description": (
            "Detect anomalies in the loan application such as applicant age out of valid range, "
            "loan amount exceeding 10x annual income, liabilities exceeding income, or unemployed "
            "applicant requesting a loan. Returns a list of detected anomalies and overall risk level."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_data": {
                    "type": "string",
                    "description": "JSON string of the full loan application data.",
                }
            },
            "required": ["application_data"],
        },
    },
]

# ── DecisionSynthesis Tools ────────────────────────────────────────────────────

DECISION_SYNTHESIS_TOOLS = [
    {
        "name": "synthesize_decision",
        "description": (
            "Synthesize a final loan decision (Approve/Reject/Review) by combining the "
            "applicant profile assessment, financial risk assessment, and original application data. "
            "Returns classification, risk_score, confidence_level, key_decision_factors, and explanation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "applicant_profile": {
                    "type": "string",
                    "description": "JSON string of the applicant profile output from Agent 1.",
                },
                "financial_risk": {
                    "type": "string",
                    "description": "JSON string of the financial risk output from Agent 2.",
                },
                "application_data": {
                    "type": "string",
                    "description": "JSON string of the original loan application data.",
                },
            },
            "required": ["applicant_profile", "financial_risk", "application_data"],
        },
    },
    {
        "name": "calculate_overall_risk_score",
        "description": (
            "Calculate a weighted overall risk score (0-100) from individual risk components. "
            "Weights: credit 30%, loan amount 25%, DTI 25%, employment 20%."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "credit_risk_score": {
                    "type": "number",
                    "description": "Credit risk score (0-100) from assess_credit_risk.",
                },
                "loan_amount_risk_score": {
                    "type": "number",
                    "description": "Loan amount risk score (0-100) from assess_loan_amount_risk.",
                },
                "dti_ratio": {
                    "type": "number",
                    "description": "Debt-to-income ratio (0.0 to 1.0+) from calculate_financial_metrics.",
                },
                "employment_risk": {
                    "type": "string",
                    "description": "Employment risk level: low, medium, or high.",
                },
                "anomaly_count": {
                    "type": "integer",
                    "description": "Number of anomalies detected by detect_anomalies.",
                },
            },
            "required": [
                "credit_risk_score",
                "loan_amount_risk_score",
                "dti_ratio",
                "employment_risk",
                "anomaly_count",
            ],
        },
    },
    {
        "name": "check_regulatory_compliance",
        "description": (
            "Check the loan application for regulatory compliance flags "
            "(age limits, income presence, loan amount bounds, application timestamp). "
            "Returns compliance_flags list and is_compliant boolean."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_data": {
                    "type": "string",
                    "description": "JSON string of the full loan application data.",
                }
            },
            "required": ["application_data"],
        },
    },
]

# ── NotificationSystem Tools ───────────────────────────────────────────────────

NOTIFICATION_SYSTEM_TOOLS = [
    {
        "name": "log_decision",
        "description": (
            "Log the loan decision in the audit trail and generate a unique case ID. "
            "Returns case_id, timestamp, and audit entry details."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "Unique application identifier.",
                },
                "decision": {
                    "type": "string",
                    "description": "Loan decision: Approve, Reject, or Review.",
                },
                "risk_score": {
                    "type": "number",
                    "description": "Overall risk score (0-100).",
                },
                "confidence_level": {
                    "type": "number",
                    "description": "Confidence level (0.0-1.0).",
                },
            },
            "required": ["application_id", "decision", "risk_score", "confidence_level"],
        },
    },
    {
        "name": "send_notification",
        "description": (
            "Prepare and record a notification to the applicant about their loan decision. "
            "Returns the notification message and delivery status."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "Unique application identifier.",
                },
                "decision": {
                    "type": "string",
                    "description": "Loan decision: Approve, Reject, or Review.",
                },
                "applicant_email": {
                    "type": "string",
                    "description": "Applicant email address. Defaults to applicant@example.com if not provided.",
                },
            },
            "required": ["application_id", "decision"],
        },
    },
    {
        "name": "create_summary",
        "description": (
            "Create a human-readable summary of the entire loan decision process "
            "including decision, risk score, and key contributing factors."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "Unique application identifier.",
                },
                "decision": {
                    "type": "string",
                    "description": "Loan decision: Approve, Reject, or Review.",
                },
                "risk_score": {
                    "type": "number",
                    "description": "Overall risk score (0-100).",
                },
                "key_factors": {
                    "type": "string",
                    "description": "JSON string list of key decision factors.",
                },
            },
            "required": ["application_id", "decision", "risk_score", "key_factors"],
        },
    },
]
