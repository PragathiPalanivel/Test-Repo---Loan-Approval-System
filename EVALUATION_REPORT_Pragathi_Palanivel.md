# GEN-AI Case Study – Executive Summary Report

---

## Details of Submission

| Field | Value |
|---|---|
| **Participant** | Pragathi Palanivel |
| **Case Study** | Agentic AI Intelligent Loan Approval System |
| **Date** | 2026-07-06 |
| **Overall Score** | 8 / 10 |
| **Grade** | Good |
| **Status** | Pass |

---

## Evaluation Summary Table

| Submission Complete (Yes/No) | Business Understanding | Architecture Quality | Agent Design Quality | Workflow Clarity | Explainability & Auditability | Implementation Readiness | Score (out of 10) | Key Remarks |
|---|---|---|---|---|---|---|---|---|
| Yes (with noted gaps) | Excellent — clear loan risk domain understanding, aligned with all three objectives | Good — 5-layer architecture is well-structured; LangGraph is listed and documented but not actually used in code | Good — all 4 agents implemented with correct outputs; MCP servers exist but are not wired into agent calls | Good — sequential flow is well-defined with WorkflowState audit trail; LangChain/LangGraph DSL absent | Excellent — risk score, confidence level, key factors, 5-liner summaries, full audit trail per application | Strong — end-to-end system is working, tested, Dockerised, and documented | **8** | Functional, well-structured submission with strong explainability. Two architectural gaps: LangGraph claimed but not used; MCP servers defined but disconnected from agent runtime. |

---

## Step 1: Submission Completeness Check

| Required Component | Present | Evidence | Notes |
|---|---|---|---|
| Business understanding of the loan approval problem | ✅ Yes | README.md, ARCHITECTURE.md, utils/prompts.py | Clear articulation of Approve / Review / Reject outcomes, DTI, credit risk, employment stability |
| Multi-agent / Agentic AI architecture | ✅ Yes | orchestration/workflow_graph.py, ARCHITECTURE.md | 4 specialised agents implemented and sequenced |
| Streamlit-based UI | ✅ Yes | ui/app.py | Full form submission, history, statistics, download JSON; ~600 lines |
| FastAPI-based microservice layer | ✅ Yes | api/main.py | 8 REST endpoints, Pydantic request/response models, CORS, lifespan management |
| LangGraph-based orchestration | ⚠️ Partial | orchestration/workflow_graph.py, requirements.txt | LangGraph is in requirements.txt and prominently described in README/ARCHITECTURE documentation, but **no LangGraph StateGraph, node, or edge is constructed in code**. Orchestration is implemented as direct sequential async Python method calls inside `LoanApprovalOrchestrator`. |
| MCP-based agent communication | ⚠️ Partial | mcp_servers/*.py | Four MCP servers are implemented using `mcp.server.Server` with tool decorators. However, **none of the agent methods in workflow_graph.py call any MCP tool**. Agents invoke Claude directly via the Anthropic SDK with structured prompts. MCP servers exist as standalone modules but are not connected to the running workflow. |
| All 4 expected agents | ✅ Yes | workflow_graph.py, utils/prompts.py | Applicant Profile, Financial Risk, Loan Decision, Compliance & Action — all present with correct outputs |
| End-to-end workflow explanation | ✅ Yes | README.md, ARCHITECTURE.md | Detailed data flow diagram, per-step description, decision algorithm documented |
| Technology stack documented | ✅ Yes | requirements.txt, config.py, README.md | Anthropic SDK, FastAPI, Streamlit, SQLite, Pydantic, uvicorn listed |
| Explainability / auditable decisions | ✅ Yes | orchestration/state.py, api/main.py, ui/app.py | Audit trail entries at every step, risk score, confidence level, key decision factors, 5-liner explanations |

**Completeness Verdict:** The submission is present and substantially complete. Two architectural gaps — LangGraph not operationally implemented and MCP servers not connected to agents — are noted but do not prevent evaluation. Scoring proceeds.

---

## Step 2: Solution Review by Dimension

### Dimension 1: Business Understanding & Alignment

**Strengths:**
- The participant demonstrates clear understanding of the loan approval business problem: income stability, debt-to-income ratio, credit risk classification, employment risk, and regulatory compliance are all correctly contextualised.
- The three decision outcomes (Approve / Review / Reject) are correctly modelled with explicit, transparent criteria aligned to real lending practice.
- Business objectives are met: automation, speed/consistency, explainability, and scalability are all addressed by distinct system layers.
- A dedicated `DECISION_LOGIC_UPDATE.md` shows awareness of real-world edge cases (prompt calibration to avoid false "Review" verdicts for strong applicants).
- Banking/compliance language is used correctly throughout: DTI thresholds, credit score tiers, employment risk levels, case IDs for audit.

**Score Indicator:** Excellent

---

### Dimension 2: Agentic AI Architecture & Design

**Strengths:**
- Five-layer architecture is well-conceived: Presentation (Streamlit) → API (FastAPI) → Orchestration (LoanApprovalOrchestrator) → Agents (4×) → Data/MCP layer.
- Separation of concerns is clean: business logic in prompts, data access in MCP servers, orchestration in workflow_graph.py, persistence in database.py.
- `WorkflowState` dataclass cleanly separates input (`LoanApplication`) from intermediate outputs and audit trail.
- SQLite database with proper schema, indexes, and JSON-serialised agent output blobs shows production-awareness.
- Docker and docker-compose configuration included.

**Gaps:**
- LangGraph is documented as the orchestration engine throughout README and ARCHITECTURE, but `workflow_graph.py` contains no LangGraph imports and no graph construction. The `LoanApprovalOrchestrator` class is a plain async Python class. This is a misrepresentation of the technology used.
- MCP servers are architecturally correct in design, but the agents do not call them. The system works through direct Claude API calls with system prompts, not tool-based MCP invocation. The diagram in ARCHITECTURE.md showing agent → MCP → Claude does not match the actual code flow (agent → Claude directly, with MCP as unused parallel modules).

**Score Indicator:** Good (gap on LangGraph and MCP connectivity reduces from Excellent)

---

### Dimension 3: Orchestration & Workflow Quality

**Strengths:**
- The five-step sequential flow (validate → profile → risk → decision → compliance) is logical and complete for a loan processing pipeline.
- State transitions are tracked via `state.status` and `state.add_audit_entry()` at every step.
- Error handling is layered: validation stops the workflow early; agent errors are logged and the workflow attempts to continue (graceful degradation).
- Manual review routing is handled: the Loan Decision Agent can return "Review" which is propagated as a distinct outcome.
- `state.errors` list accumulates non-fatal issues without killing the process.

**Gaps:**
- Because LangGraph is not used, there is no graph-based conditional branching, no retry nodes, and no parallel execution. The workflow is strictly linear.
- Agent-to-agent data sharing is managed by Python state mutation, which is functional but does not demonstrate LangGraph's declarative state routing capability.

**Score Indicator:** Good

---

### Dimension 4: Agent Responsibilities & MCP Usage

#### Applicant Profile Agent
| Expected Output | Present in Code | Notes |
|---|---|---|
| income_stability_score | ✅ | Scored 85–90 (salaried), 60–75 (self-employed), 50–65 (contract), 40–60 (seasonal) |
| employment_risk | ✅ | low / medium / high mapped to employment_type |
| credit_history_summary | ✅ | Returned in profile_summary / credit_history_summary |
| application_completeness_flags | ✅ (updated) | Initially flagged missing fields not in UI; corrected in utils/prompts.py |

#### Financial Risk Analysis Agent
| Expected Output | Present in Code | Notes |
|---|---|---|
| debt_to_income_ratio | ✅ | DTI formula explicitly in FINANCIAL_RISK_PROMPT |
| credit_score_risk_level | ✅ | 750+ = low, 650–749 = medium, <650 = high |
| loan_amount_risk | ✅ | loan_to_income_ratio calculated |
| anomaly_detection | ✅ | Handled in agent response |
| reasoning | ✅ | Required in prompt output |

#### Loan Decision Agent
| Expected Output | Present in Code | Notes |
|---|---|---|
| classification (Approve/Reject/Review) | ✅ | With explicit rule table in prompt |
| risk_score (0–100) | ✅ | Extracted and stored in state.risk_score |
| confidence_level | ✅ | Normalised 0–1, stored in state.confidence_level |
| key_decision_factors | ✅ | List of 3–5 factors |
| explanation | ✅ | Consumer-facing explanation |

#### Compliance & Action Orchestrator Agent
| Expected Output | Present in Code | Notes |
|---|---|---|
| action_taken | ✅ | Summary of logged actions |
| notification_sent | ✅ | Boolean field |
| case_id | ✅ | Extracted from agent output, stored in state.case_id |
| timestamp | ✅ | ISO format |
| summary | ✅ | Decision process summary |

#### MCP Usage Assessment
- All four MCP servers (`applicant_db`, `risk_rules_db`, `decision_synthesis`, `notification_system`) are correctly implemented using `mcp.server.Server` with `@server.call_tool()` decorators and well-defined tool schemas.
- The MCP business logic (DTI calculation, credit risk levels, anomaly detection, decision synthesis, notification messages, audit trail logging) is correctly implemented within helper functions inside each server.
- **Critical gap:** The MCP servers are never instantiated or called in `workflow_graph.py`. The agents send prompts directly to Claude and receive LLM text responses. MCP tools are never registered as tools in any `client.messages.create()` call. The `tools=` parameter is absent from all agent API calls.
- The `NotificationSystem` MCP server's `log_decision` and `create_summary` tools, which were intended to produce the case_id and audit log, are instead simulated by a separate Claude prompt in `run_compliance_agent()`.

**Score Indicator:** Good (all agent responsibilities correctly implemented; MCP design is correct but not operationally integrated)

---

### Dimension 5: Technology Stack & Implementation Relevance

| Technology | Present in Code | Usage |
|---|---|---|
| Streamlit | ✅ | Full UI with forms, session state, download button, history, statistics |
| FastAPI | ✅ | 8 REST endpoints, Pydantic models, CORS, async handlers, lifespan |
| LangGraph | ❌ | In requirements.txt and documentation only; no import or usage in runtime code |
| LangChain | ❌ | In requirements.txt only; no usage in code |
| Anthropic SDK | ✅ | `from anthropic import Anthropic`; used correctly in all 4 agents |
| MCP (mcp.server) | ✅ (design) | 4 servers built with correct framework; not connected to agent runtime |
| Prompt engineering | ✅ | Well-structured system prompts with explicit decision criteria, DTI formulas, employment risk tables |
| Python (asyncio, dataclasses, pydantic) | ✅ | Async agents, dataclass state, Pydantic request/response models |
| Claude Sonnet 4.6 | ✅ | `global.anthropic.claude-sonnet-4-6` configured in config.py |
| SQLite | ✅ | Schema, indexes, CRUD functions, JSON serialisation of agent outputs |

**Score Indicator:** Good (two listed technologies — LangGraph and LangChain — not operationally used; all others correctly and meaningfully applied)

---

### Dimension 6: Decision Quality, Explainability & Auditability

**Strengths:**
- Decision logic is explicit and rule-based in `LOAN_DECISION_PROMPT`: separate Approve / Reject / Review condition tables with named thresholds.
- Risk score (0–100) and confidence level (0.0–1.0) are quantified and stored per application.
- Key decision factors are a labelled list of 3–5 causal drivers.
- Applicant-facing explanation in plain language is required in every agent response.
- Per-application audit trail (`state.audit_trail`) records `workflow_started`, `validation_passed`, `applicant_profile_completed`, `financial_risk_completed`, `decision_completed`, `compliance_completed` with timestamps.
- UI provides a 5-liner structured summary (verdict, risk/confidence, primary factor, secondary factor, next step) visible both on decision screen and in application history.
- JSON log download feature allows offline audit of all submitted applications.
- `GET /audit-trail/{application_id}` endpoint makes audit programmatically accessible.

**Score Indicator:** Excellent

---

### Dimension 7: Code / Implementation Readiness

**Strengths:**
- The system is fully operational — FastAPI server runs on port 8000, Streamlit UI on port 8501, end-to-end loan applications were submitted and decisions received during the session.
- All critical bugs were identified and fixed (API routing, download button constraint, decision logic prompt regression).
- SQLite database is auto-initialised with schema and indexes on startup.
- `config.py` with `pydantic_settings` cleanly externalises all configuration to environment variables.
- Docker and docker-compose files present for containerised deployment.
- Tests written for all three decision scenarios (Approve, Review, Reject) with assertions.
- Multiple documentation files: README.md, ARCHITECTURE.md, TEST_SCENARIOS.md, QUICKSTART.md.
- `utils/helpers.py` provides shared utilities (JSON extraction, ID generation, timestamp).
- The live walkthrough of issues during development (prompts updated, MCP gaps discussed, UI bugs resolved) demonstrates practical implementation competency.

**Minor issues:**
- Test file uses `asyncio.get_event_loop()` which raises `DeprecationWarning` in Python 3.10+; should use `asyncio.run()`.
- `GET /details/{application_id}` returns a hardcoded `explanation` of `"See key factors and details above"` instead of the actual LLM explanation.
- `requirements.txt` includes `langchain>=0.1.0`, `langgraph>=0.0.20`, `sqlalchemy>=2.0.0` which are not used in the current code.
- In-memory `AUDIT_TRAIL` list in `notification_system.py` would not survive process restarts; was intended to use the SQLite layer.

**Score Indicator:** Good–Strong

---

## Step 3: Scoring

| Dimension | Score |
|---|---|
| Business Understanding & Alignment | 9/10 |
| Agentic AI Architecture & Design | 7/10 |
| Orchestration & Workflow Quality | 8/10 |
| Agent Responsibilities & MCP Usage | 7/10 |
| Technology Stack & Implementation Relevance | 7/10 |
| Decision Quality, Explainability & Auditability | 9/10 |
| Code / Implementation Readiness | 8/10 |

**Overall Score: 8 / 10**

**Scoring Rationale:** The submission is technically strong, fully operational, and demonstrates genuine end-to-end implementation capability. The business domain is well understood and the decision logic is accurate. The primary deductions are for two architectural gaps: (1) LangGraph is stated as the orchestration framework in all documentation but is absent from the actual code — the orchestration is done via sequential Python async methods, which works but does not demonstrate LangGraph's declarative state-machine capabilities; (2) MCP servers are correctly designed and built as standalone modules but are not invoked by any agent during runtime, reducing MCP from an active agent communication mechanism to a disconnected design artefact. Both gaps are correctable and the overall system quality is strong.

---

## Final Recommendations for Participant

### Strengths to Highlight

1. **Domain Accuracy:** DTI calculation, credit score tiers, employment risk mapping, and three-way decision logic are all correctly modelled and would pass a domain expert review.

2. **Explainability Design:** The 5-liner decision summary, structured key factors, risk/confidence scores, and full per-application audit trail are enterprise-grade explainability features that go beyond the minimum requirement.

3. **End-to-End Delivery:** The submission is not a design document — it is a working system that was run, tested, debugged, and corrected. This demonstrates real implementation competence.

4. **Microservices Thinking:** The layered architecture (UI → API → Orchestration → Agents → MCP) reflects correct separation of concerns. Each layer has a clearly scoped responsibility and its own module.

5. **MCP Server Design Quality:** The four MCP servers are correctly built using `mcp.server.Server` with well-structured tool schemas, typed parameters, and meaningful business logic in helper functions. The design is accurate even if the runtime wiring is missing.

6. **Prompt Engineering:** The three agent prompts in `utils/prompts.py` are well-crafted with explicit decision rules, numerical thresholds, field-specific instructions, and a clear output schema contract. The correction to remove non-UI fields from decision criteria shows prompt calibration maturity.

7. **Production Awareness:** SQLite with DB indexes, Docker configuration, environment variable management via pydantic-settings, CORS configuration, Pydantic input validation, and error handling in agents all indicate production-level thinking beyond a prototype.

---

### Areas for Improvement

1. **Wire MCP Servers into Agent Runtime:**
   The most impactful fix is to pass MCP tools to Claude's `client.messages.create()` calls using the `tools=` parameter. Each agent should register its corresponding MCP server's tools and call them via `tool_use` content blocks. This would make the MCP layer operational instead of decorative.
   
   Example for the Financial Risk Agent:
   ```python
   response = self.client.messages.create(
       model=self.model,
       tools=[calculate_financial_metrics_schema, assess_credit_risk_schema],
       system=FINANCIAL_RISK_PROMPT,
       messages=[...]
   )
   ```

2. **Implement Actual LangGraph Workflow:**
   Replace the sequential Python method calls in `process_application()` with a LangGraph `StateGraph`. Define nodes for each agent step and edges for conditional routing (e.g., route to manual review node when confidence < threshold). This would demonstrate the declarative workflow management that LangGraph provides.
   
   Minimum implementation:
   ```python
   from langgraph.graph import StateGraph, END
   graph = StateGraph(WorkflowState)
   graph.add_node("profile", run_applicant_profile_agent)
   graph.add_node("risk", run_financial_risk_agent)
   graph.add_edge("profile", "risk")
   # ...
   workflow = graph.compile()
   ```

3. **Fix `/details/{application_id}` Explanation Field:**
   The endpoint currently returns `"See key factors and details above"` instead of the stored LLM explanation. The `agent_outputs` JSON blob stored in the database contains the full `decision_output.explanation` — this should be retrieved and returned.

4. **Upgrade Test Patterns:**
   Replace `asyncio.get_event_loop().run_until_complete()` with `asyncio.run()` to avoid the Python 3.10 deprecation warning. Add negative test cases (Reject and Review scenarios) alongside the existing Approve tests for full decision path coverage.

5. **Persist MCP Audit Trail:**
   The `AUDIT_TRAIL` list in `notification_system.py` is in-memory and resets on restart. Since the database layer is already present, route the `log_decision` tool output to the SQLite `audit_trail` column instead of the global list.

6. **Remove Unused Dependencies:**
   `langchain>=0.1.0`, `langgraph>=0.0.20`, and `sqlalchemy>=2.0.0` are listed in `requirements.txt` but unused. Remove them to avoid version-conflict risk and deployment bloat. If LangGraph is added as recommended above, retain it at that point.

---

### Learning Outcomes Demonstrated

- **Multi-agent System Design:** The participant demonstrates clear understanding of agent decomposition, specialised responsibilities, and the value of separating profile assessment, risk analysis, decision synthesis, and compliance into distinct agents.
- **LLM Prompt Engineering:** Agent prompts show structured system-prompt design with explicit schemas, field-level instructions, and threshold tables. The prompt calibration exercise (correcting decision logic by updating prompts) demonstrates practical LLM debugging skill.
- **Microservices Architecture:** FastAPI with Pydantic models, SQLite persistence, separate config/models/database modules, and CORS middleware shows awareness of REST API best practices.
- **State Management:** `WorkflowState` as a typed dataclass with audit trail accumulation demonstrates understanding of workflow state in agentic systems.
- **UI/Backend Integration:** Streamlit session state management, form design, download features, and history views with detail toggling show frontend integration competence.
- **MCP Protocol Awareness:** Four correctly structured MCP servers show understanding of the MCP framework's tool-declaration pattern, even though runtime integration is incomplete.

---

### Final Verdict on Solution Quality

**Pragathi Palanivel's submission is a well-built, functional, and thoughtfully documented Agentic AI Loan Approval System that earns a PASS at the Good level (8/10).**

The submission successfully delivers an end-to-end working system with four specialised agents, a production-aware microservices architecture, strong decision explainability, and an auditable decision trail. The business domain is well understood and correctly modelled.

The score is held at 8 rather than 9 due to two clearly identified architectural gaps: LangGraph orchestration is described and documented throughout but is absent from the actual runtime code, and MCP servers — while correctly built — are not invoked by the agents during application processing. These are implementation gaps, not misunderstandings: the participant has demonstrated they understand both concepts in design, which makes them straightforward to close.

With the MCP-agent wiring and LangGraph graph construction added, this submission would qualify for an Excellent rating. As submitted, it is a technically sound, honest, and impressive implementation that demonstrates strong Agentic AI engineering capability.

---

*Report generated: 2026-07-06*  
*Evaluator: Senior GenAI Solution Reviewer*  
*Evaluation Framework: GEN AI Case Study Loan Approval System Evaluator Prompt v1.0*
