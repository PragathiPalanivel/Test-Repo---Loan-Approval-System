"""Workflow orchestration for loan approval — agents backed by live MCP tools."""
import json
import logging
from typing import Any, Dict, List

from anthropic import Anthropic

from orchestration.state import WorkflowState, LoanApplication
from utils.helpers import extract_json_from_text, generate_application_id, get_current_timestamp
from utils.prompts import (
    APPLICANT_PROFILE_PROMPT,
    FINANCIAL_RISK_PROMPT,
    LOAN_DECISION_PROMPT,
    COMPLIANCE_PROMPT,
)
from mcp_servers.tool_schemas import (
    APPLICANT_DB_TOOLS,
    RISK_RULES_DB_TOOLS,
    DECISION_SYNTHESIS_TOOLS,
    NOTIFICATION_SYSTEM_TOOLS,
)
from mcp_servers.tool_executor import execute_tool

logger = logging.getLogger(__name__)


class LoanApprovalOrchestrator:
    """Orchestrates the multi-agent loan approval workflow."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.client = Anthropic(api_key=api_key)
        self.model = model

    # ── MCP tool-use loop ──────────────────────────────────────────────────────

    def _call_agent_with_tools(
        self,
        system: str,
        tools: List[dict],
        user_message: str,
        max_tokens: int = 2000,
        max_iterations: int = 8,
    ) -> str:
        """Call Claude with MCP tools, iterating through tool_use turns until end_turn.

        Each time Claude returns stop_reason='tool_use', the requested MCP tool is
        executed locally via tool_executor and the result is fed back. The loop
        continues until Claude returns stop_reason='end_turn' with a final text block.
        """
        messages: List[dict] = [{"role": "user", "content": user_message}]

        for iteration in range(max_iterations):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system,
                tools=tools,
                messages=messages,
            )

            if response.stop_reason == "end_turn":
                for block in response.content:
                    if block.type == "text":
                        return block.text
                return ""

            if response.stop_reason == "tool_use":
                # Append the full assistant turn (may mix TextBlock + ToolUseBlock)
                messages.append({"role": "assistant", "content": response.content})

                # Execute every tool call and collect results
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result_json = execute_tool(block.name, block.input)
                        logger.info(
                            "MCP tool executed: %s → %s",
                            block.name,
                            result_json[:200],
                        )
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result_json,
                        })

                messages.append({"role": "user", "content": tool_results})

            else:
                # Unexpected stop reason (e.g. max_tokens mid-stream) — return any text present
                for block in response.content:
                    if hasattr(block, "text"):
                        return block.text
                return ""

        logger.warning("Agent reached max tool-use iterations (%d) without end_turn", max_iterations)
        return ""

    # ── State management ──────────────────────────────────────────────────────

    def create_workflow_state(self, application_data: Dict[str, Any]) -> WorkflowState:
        """Create initial workflow state from application data."""
        app_id = application_data.get("application_id") or generate_application_id()
        timestamp = application_data.get("application_timestamp") or get_current_timestamp()

        application = LoanApplication(
            application_id=app_id,
            applicant_id=application_data.get("applicant_id", f"APPL-{app_id}"),
            age=application_data.get("age", 0),
            income=application_data.get("income", 0),
            employment_type=application_data.get("employment_type", ""),
            credit_score=application_data.get("credit_score", 0),
            loan_amount=application_data.get("loan_amount", 0),
            tenure_months=application_data.get("tenure_months", 0),
            existing_liabilities=application_data.get("existing_liabilities", 0),
            location=application_data.get("location", ""),
            application_timestamp=timestamp,
        )

        state = WorkflowState(application=application)
        state.add_audit_entry("workflow_started", {"application_id": app_id})
        return state

    def validate_application(self, state: WorkflowState) -> WorkflowState:
        """Validate loan application data."""
        logger.info("Validating application %s", state.application.application_id)

        errors = []
        app = state.application

        if app.age <= 0 or app.age > 120:
            errors.append("Invalid age")
        if app.income < 0:
            errors.append("Invalid income")
        if not app.employment_type:
            errors.append("Employment type not specified")
        if app.credit_score < 300 or app.credit_score > 850:
            errors.append("Invalid credit score")
        if app.loan_amount <= 0:
            errors.append("Invalid loan amount")
        if app.tenure_months <= 0:
            errors.append("Invalid tenure")
        if app.existing_liabilities < 0:
            errors.append("Invalid existing liabilities")

        state.validation_result = {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "timestamp": get_current_timestamp(),
        }

        if errors:
            for error in errors:
                state.add_error(f"Validation: {error}")
            state.status = "validation_failed"
        else:
            state.add_audit_entry("validation_passed", {})

        return state

    # ── Agent 1: Applicant Profile (ApplicantDB MCP tools) ────────────────────

    async def run_applicant_profile_agent(self, state: WorkflowState) -> WorkflowState:
        """Run applicant profile analysis agent backed by ApplicantDB MCP tools."""
        logger.info("Running applicant profile agent for %s", state.application.application_id)

        if not state.validation_result or not state.validation_result["is_valid"]:
            state.add_error("Skipping applicant profile: validation failed")
            return state

        app_data_json = json.dumps({
            "applicant_id": state.application.applicant_id,
            "age": state.application.age,
            "income": state.application.income,
            "employment_type": state.application.employment_type,
            "credit_score": state.application.credit_score,
            "existing_liabilities": state.application.existing_liabilities,
            "loan_amount": state.application.loan_amount,
            "tenure_months": state.application.tenure_months,
            "location": state.application.location,
        })

        user_message = f"""Analyze this applicant using the available tools.

Application data:
{app_data_json}

Steps:
1. Call validate_application_completeness with the application data.
2. Call analyze_employment_stability for the applicant (use 3 as default years_in_employment).
3. Based on the tool results and the application data, return a JSON object with:
   - income_stability_score (0-100)
   - employment_risk (low/medium/high)
   - credit_history_summary (brief text)
   - profile_summary (brief assessment)
   - reasoning (your analysis)"""

        try:
            response_text = self._call_agent_with_tools(
                system=APPLICANT_PROFILE_PROMPT,
                tools=APPLICANT_DB_TOOLS,
                user_message=user_message,
            )
            profile = extract_json_from_text(response_text)
            state.applicant_profile = profile
            state.add_audit_entry("applicant_profile_completed", {"profile": profile})

        except Exception as e:
            state.add_error(f"Applicant profile agent failed: {str(e)}")

        return state

    # ── Agent 2: Financial Risk (RiskRulesDB MCP tools) ───────────────────────

    async def run_financial_risk_agent(self, state: WorkflowState) -> WorkflowState:
        """Run financial risk analysis agent backed by RiskRulesDB MCP tools."""
        logger.info("Running financial risk agent for %s", state.application.application_id)

        if not state.validation_result or not state.validation_result["is_valid"]:
            state.add_error("Skipping financial risk: validation failed")
            return state

        monthly_income = state.application.income / 12
        monthly_debt = state.application.existing_liabilities / 12

        app_data_json = json.dumps({
            "applicant_id": state.application.applicant_id,
            "age": state.application.age,
            "income": state.application.income,
            "employment_type": state.application.employment_type,
            "credit_score": state.application.credit_score,
            "loan_amount": state.application.loan_amount,
            "tenure_months": state.application.tenure_months,
            "existing_liabilities": state.application.existing_liabilities,
            "location": state.application.location,
            "monthly_income": round(monthly_income, 2),
            "monthly_debt": round(monthly_debt, 2),
        })

        user_message = f"""Perform a comprehensive financial risk assessment using the available tools.

Application data:
{app_data_json}

Steps:
1. Call calculate_financial_metrics (monthly_income={round(monthly_income, 2)}, \
monthly_debt={round(monthly_debt, 2)}, loan_amount={state.application.loan_amount}, \
tenure_months={state.application.tenure_months}).
2. Call assess_credit_risk (credit_score={state.application.credit_score}).
3. Call assess_loan_amount_risk (monthly_income={round(monthly_income, 2)}, \
loan_amount={state.application.loan_amount}).
4. Call detect_anomalies with the full application data JSON.
5. Using all tool results, return a JSON object with:
   - debt_to_income_ratio (0.0 to 1.0)
   - dti_risk_level (low/medium/high)
   - credit_score_risk_level (low/medium/high)
   - loan_to_income_ratio
   - overall_financial_risk (low/medium/high)
   - anomalies_detected (list)
   - reasoning (detailed risk analysis)"""

        try:
            response_text = self._call_agent_with_tools(
                system=FINANCIAL_RISK_PROMPT,
                tools=RISK_RULES_DB_TOOLS,
                user_message=user_message,
            )
            risk = extract_json_from_text(response_text)
            state.financial_risk = risk
            state.add_audit_entry("financial_risk_completed", {"risk": risk})

        except Exception as e:
            state.add_error(f"Financial risk agent failed: {str(e)}")

        return state

    # ── Agent 3: Loan Decision (DecisionSynthesis MCP tools) ──────────────────

    async def run_loan_decision_agent(self, state: WorkflowState) -> WorkflowState:
        """Run loan decision synthesis agent backed by DecisionSynthesis MCP tools."""
        logger.info("Running loan decision agent for %s", state.application.application_id)

        if not state.applicant_profile or not state.financial_risk:
            state.add_error("Skipping decision: missing agent outputs")
            return state

        profile_json = json.dumps(state.applicant_profile)
        risk_json = json.dumps(state.financial_risk)
        app_data_json = json.dumps({
            "applicant_id": state.application.applicant_id,
            "age": state.application.age,
            "income": state.application.income,
            "employment_type": state.application.employment_type,
            "credit_score": state.application.credit_score,
            "loan_amount": state.application.loan_amount,
            "tenure_months": state.application.tenure_months,
            "existing_liabilities": state.application.existing_liabilities,
            "location": state.application.location,
        })

        user_message = f"""Make a final loan decision using the available tools.

APPLICANT PROFILE (from Agent 1):
{profile_json}

FINANCIAL RISK (from Agent 2):
{risk_json}

Steps:
1. Call synthesize_decision with the applicant profile, financial risk, and application data below.
2. Optionally call calculate_overall_risk_score with the individual risk components.
3. Optionally call check_regulatory_compliance with the application data.
4. Using all tool results, return a JSON object with:
   - classification (Approve/Reject/Review)
   - risk_score (0-100)
   - confidence_level (0-100)
   - key_decision_factors (list of 3-5 factors)
   - explanation (clear explanation for the applicant)
   - reasoning (your decision logic)

Application data for tool calls:
{app_data_json}"""

        try:
            response_text = self._call_agent_with_tools(
                system=LOAN_DECISION_PROMPT,
                tools=DECISION_SYNTHESIS_TOOLS,
                user_message=user_message,
            )
            decision = extract_json_from_text(response_text)
            state.decision_output = decision

            state.final_decision = decision.get("classification", "Review")
            state.risk_score = decision.get("risk_score", 50)
            # confidence_level may come as 0-100 (from LLM) or 0-1 (normalised); handle both
            raw_confidence = decision.get("confidence_level", 50)
            state.confidence_level = raw_confidence / 100 if raw_confidence > 1 else raw_confidence

            state.add_audit_entry("decision_completed", {"decision": decision})

        except Exception as e:
            state.add_error(f"Decision agent failed: {str(e)}")
            state.final_decision = "Review"
            state.confidence_level = 0.5

        return state

    # ── Agent 4: Compliance (NotificationSystem MCP tools) ───────────────────

    async def run_compliance_agent(self, state: WorkflowState) -> WorkflowState:
        """Run compliance and action orchestrator agent backed by NotificationSystem MCP tools."""
        logger.info("Running compliance agent for %s", state.application.application_id)

        if not state.final_decision:
            state.add_error("Skipping compliance: no decision made")
            return state

        key_factors = (
            state.decision_output.get("key_decision_factors", [])
            if state.decision_output else []
        )
        key_factors_json = json.dumps(key_factors)

        user_message = f"""Execute compliance actions for this loan decision using the available tools.

Application ID: {state.application.application_id}
Decision: {state.final_decision}
Risk Score: {state.risk_score}
Confidence: {state.confidence_level}
Key Factors: {key_factors_json}

Steps:
1. Call log_decision to record the decision in the audit trail and obtain a case ID.
2. Call send_notification to prepare the applicant notification.
3. Call create_summary to generate a human-readable decision summary.
4. Using all tool results, return a JSON object with:
   - action_taken (summary of actions performed)
   - notification_sent (true/false)
   - case_id (from log_decision result)
   - timestamp (from log_decision result)
   - summary (from create_summary result)"""

        try:
            response_text = self._call_agent_with_tools(
                system=COMPLIANCE_PROMPT,
                tools=NOTIFICATION_SYSTEM_TOOLS,
                user_message=user_message,
                max_tokens=1500,
            )
            compliance = extract_json_from_text(response_text)
            state.compliance_output = compliance
            state.case_id = compliance.get("case_id", f"CASE-{state.application.application_id}")

            state.add_audit_entry("compliance_completed", {"compliance": compliance})

        except Exception as e:
            state.add_error(f"Compliance agent failed: {str(e)}")
            state.case_id = f"CASE-{state.application.application_id}"

        state.status = "completed"
        state.end_time = get_current_timestamp()
        return state

    # ── Main entry point ──────────────────────────────────────────────────────

    async def process_application(self, application_data: Dict[str, Any]) -> WorkflowState:
        """Process a complete loan application through all four MCP-backed agents."""
        logger.info("Starting loan application processing")

        state = self.create_workflow_state(application_data)

        state = self.validate_application(state)
        if not state.validation_result["is_valid"]:
            state.status = "failed"
            return state

        state = await self.run_applicant_profile_agent(state)
        state = await self.run_financial_risk_agent(state)
        state = await self.run_loan_decision_agent(state)
        state = await self.run_compliance_agent(state)

        logger.info(
            "Application processing completed: %s — %s",
            state.application.application_id,
            state.final_decision,
        )
        return state
