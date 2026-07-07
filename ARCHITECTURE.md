# System Architecture Documentation

## Overview

The Multi-Agent Loan Approval System is built on a microservices architecture with loosely coupled components communicating through standard interfaces. The system uses LangGraph for workflow orchestration and Claude Sonnet 4.6 for intelligent decision-making.

## System Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Streamlit Web Application (Port 8501)                   │  │
│  │  - Interactive form for loan submission                   │  │
│  │  - Real-time decision display                             │  │
│  │  - Application history and audit trail viewing            │  │
│  │  - System statistics dashboard                            │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────┬──────────────────────────────────────────────┘
                  │ HTTP REST API
┌─────────────────▼──────────────────────────────────────────────┐
│                     API LAYER                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  FastAPI Microservice (Port 8000)                        │  │
│  │  - POST /apply - Submit application                       │  │
│  │  - GET /status/{id} - Check status                        │  │
│  │  - GET /details/{id} - Get full decision                  │  │
│  │  - GET /audit-trail/{id} - View audit trail              │  │
│  │  - GET /statistics - System statistics                    │  │
│  │  - Request validation & response formatting              │  │
│  │  - Error handling and logging                             │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────┬──────────────────────────────────────────────┘
                  │ Python async functions
┌─────────────────▼──────────────────────────────────────────────┐
│              ORCHESTRATION LAYER                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  LangGraph Orchestration Engine                          │  │
│  │  - Workflow state management (WorkflowState)              │  │
│  │  - Sequential agent orchestration                         │  │
│  │  - Error handling and recovery                            │  │
│  │  - Audit trail tracking                                   │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────┬──────────────────────────────────────────────┘
                  │ Agent invocation
        ┌─────────┼─────────┬──────────┐
        │         │         │          │
┌───────▼──┐ ┌───▼─────┐ ┌─▼──────┐ ┌▼────────┐
│ Applicant│ │Financial│ │ Loan   │ │Compliance
│ Profile  │ │  Risk   │ │Decision│ │& Action
│  Agent   │ │ Agent   │ │ Agent  │ │ Agent
└───────┬──┘ └───┬─────┘ └─┬──────┘ └┬────────┘
        │        │         │         │
        └────────┼─────────┼────────┬┘
                 │ Claude Sonnet 4.6 (via API)
                 │
        ┌────────▼─────────────────┐
        │ Anthropic API            │
        │ claude-sonnet-4-20250514  │
        └────────┬─────────────────┘
                 │ LLM Response
        ┌────────▼─────────────────┐
        │ MCP Server Communication │
        └────────┬─────────────────┘
        ┌─────────┼──────────┬──────────┐
        │         │          │          │
┌───────▼──┐ ┌───▼─────┐ ┌──▼──────┐ ┌▼────────┐
│ Applicant│ │ Risk    │ │Decision  │ │Notif.
│ Database │ │ Rules   │ │Synthesis │ │System
│ MCP      │ │ MCP     │ │ MCP      │ │ MCP
└──────────┘ └─────────┘ └──────────┘ └─────────┘
        │         │          │          │
        │ In-Memory Data / Calculations
        │
        └─────────────────────────────┐
                                      │
                    ┌─────────────────▼────────┐
                    │  SQLite Database         │
                    │  - Applications Table    │
                    │  - Audit Trail Logs      │
                    │  (data/applications.db)  │
                    └──────────────────────────┘
```

## Component Details

### 1. Presentation Layer

**Streamlit Web Application** (`ui/app.py`)

Responsibilities:
- User-friendly interface for loan applications
- Form validation and data collection
- Real-time decision display
- Application history management
- Statistics visualization

Features:
- **New Application Tab**: Form to submit loan applications
- **Application History Tab**: View all submitted applications
- **Statistics Tab**: System-wide performance metrics
- **Responsive Design**: Works on desktop and mobile

Technologies:
- Streamlit (web framework)
- Session state management
- Real-time API polling

---

### 2. API Layer

**FastAPI Microservice** (`api/main.py`)

Endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/apply` | POST | Submit new loan application |
| `/status/{id}` | GET | Get application processing status |
| `/details/{id}` | GET | Get full decision with reasoning |
| `/audit-trail/{id}` | GET | View complete audit trail |
| `/applicant/{id}` | GET | Get all applications for applicant |
| `/statistics` | GET | System-wide statistics |
| `/health` | GET | Health check endpoint |
| `/docs` | GET | Swagger/OpenAPI documentation |

Request/Response Models (`api/models.py`):
- `LoanApplicationRequest`: Input validation
- `DecisionResponse`: Decision result format
- `DetailedDecisionResponse`: Full analysis output
- `AuditTrailResponse`: Audit trail format

Database Layer (`api/database.py`):
- SQLite operations (CRUD)
- Application persistence
- Statistics aggregation
- Audit trail storage

---

### 3. Orchestration Layer

**LangGraph Orchestration Engine** (`orchestration/workflow_graph.py`)

Responsibilities:
- Coordinate multi-agent workflow
- Manage application state through process
- Handle agent sequencing and dependencies
- Track audit trail and decisions
- Error handling and recovery

Workflow Sequence:
```
1. Create Workflow State
   └─ Initialize with application data
   
2. Validate Input
   └─ Check required fields and value ranges
   
3. Applicant Profile Agent
   └─ Income stability, employment risk, credit history
   
4. Financial Risk Agent
   └─ DTI ratio, credit risk, loan risk, anomalies
   
5. Loan Decision Agent
   └─ Synthesize assessments into decision
   
6. Compliance Agent
   └─ Log decision, generate case ID
   
7. Return Final State
   └─ Complete workflow with results
```

State Management (`orchestration/state.py`):
- `LoanApplication`: Input data structure
- `WorkflowState`: Complete workflow state tracking
- Audit trail entries
- Error collection

---

### 4. Agent Layer

**Four Specialized Agents** (via Claude Sonnet 4.6)

#### 4.1 Applicant Profile Agent
```python
Inputs:
- Applicant ID, age, income, employment type
- Credit score, credit history
- Existing liabilities

Processing:
- Query ApplicantDB MCP server
- Analyze employment stability
- Assess income consistency
- Calculate stability scores

Outputs:
{
  "income_stability_score": 85,
  "employment_risk": "low",
  "credit_history_summary": "...",
  "application_completeness_flags": [],
  "reasoning": "..."
}
```

#### 4.2 Financial Risk Analysis Agent
```python
Inputs:
- Monthly income and debt
- Loan amount and tenure
- Credit score, age
- Application data

Processing:
- Calculate DTI ratio
- Assess credit risk level
- Evaluate loan amount risk
- Detect anomalies

Outputs:
{
  "debt_to_income_ratio": 0.38,
  "credit_score_risk_level": "low",
  "loan_amount_risk": "medium",
  "anomalies_detected": [],
  "reasoning": "..."
}
```

#### 4.3 Loan Decision Agent
```python
Inputs:
- Applicant profile assessment
- Financial risk analysis
- Applicant data

Processing:
- Synthesize all inputs
- Apply decision rules
- Calculate risk score
- Determine confidence level

Outputs:
{
  "classification": "Approve|Reject|Review",
  "risk_score": 0-100,
  "confidence_level": 0-100,
  "key_decision_factors": [...],
  "explanation": "...",
  "regulatory_flags": [...]
}
```

#### 4.4 Compliance & Action Orchestrator Agent
```python
Inputs:
- Final decision
- Risk score, confidence level
- Decision factors

Processing:
- Log decision in audit trail
- Generate case ID
- Prepare notifications
- Check compliance

Outputs:
{
  "action_taken": "...",
  "notification_sent": true,
  "case_id": "CASE-...",
  "timestamp": "2024-01-15T...",
  "summary": "..."
}
```

---

### 5. MCP Server Layer

**Four MCP Servers** provide data and calculation services

#### 5.1 ApplicantDB MCP Server (`mcp_servers/applicant_db.py`)
```
Tools:
- get_applicant_profile(applicant_id)
  └─ Returns: profile data, credit history, stability scores
  
- analyze_employment_stability(type, years)
  └─ Returns: employment risk, stability score
  
- validate_application_completeness(app_data)
  └─ Returns: completeness check, missing fields
```

#### 5.2 RiskRulesDB MCP Server (`mcp_servers/risk_rules_db.py`)
```
Tools:
- calculate_financial_metrics(income, debt, loan, tenure)
  └─ Returns: DTI, EMI, debt coverage ratios
  
- assess_credit_risk(credit_score)
  └─ Returns: risk level, risk score, description
  
- assess_loan_amount_risk(income, loan_amount)
  └─ Returns: loan-to-income ratio, risk level
  
- detect_anomalies(application_data)
  └─ Returns: list of anomalies, risk assessment
```

#### 5.3 DecisionSynthesis MCP Server (`mcp_servers/decision_synthesis.py`)
```
Tools:
- synthesize_decision(profile, risk, app_data)
  └─ Returns: decision, risk score, confidence, factors
  
- calculate_overall_risk_score(...)
  └─ Returns: weighted overall risk
  
- check_regulatory_compliance(app_data)
  └─ Returns: compliance flags, compliance status
```

#### 5.4 NotificationSystem MCP Server (`mcp_servers/notification_system.py`)
```
Tools:
- log_decision(app_id, decision, risk, confidence)
  └─ Logs to audit trail, returns case_id
  
- send_notification(app_id, decision, email)
  └─ Prepares notification message
  
- get_audit_trail(app_id)
  └─ Returns: complete audit trail
  
- create_summary(app_id, decision, ...)
  └─ Returns: formatted summary
```

---

### 6. Data Persistence Layer

**SQLite Database** (`data/applications.db`)

Tables:

```sql
CREATE TABLE applications (
  id INTEGER PRIMARY KEY,
  application_id TEXT UNIQUE,
  applicant_id TEXT,
  status TEXT,
  final_decision TEXT,
  risk_score REAL,
  confidence_level REAL,
  case_id TEXT,
  application_data TEXT (JSON),
  agent_outputs TEXT (JSON),
  audit_trail TEXT (JSON),
  created_at TEXT,
  updated_at TEXT
);

Indexes:
- application_id
- applicant_id
```

---

## Data Flow

### Complete Request Flow

```
1. USER INPUT (Streamlit UI)
   └─ Submits loan application form
   
2. API SUBMISSION (FastAPI)
   POST /apply
   └─ Validates input using Pydantic models
   
3. ORCHESTRATION (LangGraph)
   ├─ Create WorkflowState
   ├─ Validate application
   └─ Return state
   
4. AGENT 1: Applicant Profile
   ├─ Call Claude with application data
   ├─ Query ApplicantDB MCP server
   └─ Get profile assessment
   
5. AGENT 2: Financial Risk
   ├─ Call Claude with application + profile
   ├─ Query RiskRulesDB MCP server
   └─ Get risk assessment
   
6. AGENT 3: Loan Decision
   ├─ Call Claude with all assessments
   ├─ Query DecisionSynthesis MCP server
   └─ Get decision (Approve/Reject/Review)
   
7. AGENT 4: Compliance
   ├─ Call Claude with decision
   ├─ Query NotificationSystem MCP server
   ├─ Log to audit trail
   └─ Get case ID
   
8. DATABASE PERSISTENCE
   └─ Save application + results
   
9. API RESPONSE
   ├─ Return DecisionResponse
   
10. UI DISPLAY
    ├─ Show decision with color coding
    ├─ Display key factors
    └─ Offer detailed view options
```

---

## Decision Making Algorithm

### Risk Score Calculation

```
Risk Score = (Credit_Risk × 0.30) 
           + (Loan_Risk × 0.25)
           + (DTI_Risk × 0.25)
           + (Employment_Risk × 0.20)
           + (Anomalies_Penalty × 0.05)

Where:
- Credit_Risk: 0-100 based on credit score
- Loan_Risk: 0-100 based on loan-to-income ratio
- DTI_Risk: DTI_Ratio × 100 (0-100 clamped)
- Employment_Risk: 20 (low), 55 (medium), 85 (high)
- Anomalies_Penalty: 5 points per anomaly (max 20)
```

### Confidence Calculation

```
Confidence = (Credit_Score_Norm × 0.4)
           + (DTI_Score × 0.3)
           + (Employment_Score × 0.2)
           + (Income_Stability/100 × 0.1)
           - (Anomalies × 0.1 each)

Where values are normalized to 0-1 range
```

### Decision Rules

```
IF confidence >= 0.75 AND credit_score >= 700 AND dti_ratio <= 0.40
   THEN Approve

ELSE IF confidence < 0.50 OR credit_score < 600 OR dti_ratio > 0.60
   THEN Reject

ELSE
   THEN Review
```

---

## Error Handling

### Validation Errors
- Invalid age, income, credit score ranges
- Missing required fields
- Type validation failures

### Processing Errors
- API timeout (retry with exponential backoff)
- MCP server unavailability
- LLM response parsing failures

### Recovery Strategy
- Store error in state.errors array
- Continue workflow if possible
- Flag for manual review if critical
- Log all errors in audit trail

---

## Scalability Considerations

### Current Limitations
- SQLite handles single-user/low-concurrency scenarios
- No built-in caching
- No rate limiting
- Synchronous processing

### Production Recommendations
1. **Database**: Migrate to PostgreSQL with connection pooling
2. **Caching**: Add Redis for frequently accessed applicant data
3. **Queuing**: Use Celery + RabbitMQ for async processing
4. **Load Balancing**: Deploy multiple API instances
5. **Monitoring**: Add DataDog/New Relic for observability
6. **CDN**: Serve Streamlit UI through CDN

---

## Security Architecture

### Input Validation
- Pydantic models validate all inputs
- Type checking and range validation
- No SQL injection possible (uses parameterized queries)

### API Security
- CORS configured
- Rate limiting (recommended for production)
- Input sanitization

### Data Security
- Sensitive data in environment variables
- No credentials in code
- Audit trail for compliance

### Deployment Security
- Use HTTPS in production
- API key authentication (recommended)
- Database encryption at rest
- Network isolation with private subnets

---

## Testing Strategy

### Unit Tests
- Test individual MCP servers
- Test validation logic
- Test state management

### Integration Tests
- Test full workflow execution
- Test API endpoints
- Test database operations

### Load Tests
- Test concurrent applications
- Measure API latency
- Monitor database performance

### Example Tests
See `tests/test_workflow.py` for test patterns

---

## Deployment Architecture

### Local Development
```
Streamlit UI (8501)
        ↓
FastAPI API (8000)
        ↓
SQLite Database
        ↓
Claude API
```

### Docker Container
```
Dockerfile
        ↓
Docker Image: loan-approval-system
        ↓
Container 1: API (8000)
Container 2: UI (8501)
        ↓
Shared Volume: /app/data
```

### Production (AWS)
```
CloudFront CDN
        ↓
ALB (Application Load Balancer)
        ├─ ECS Task 1: API (port 8000)
        ├─ ECS Task 2: API (port 8000)
        └─ ECS Task N: API (port 8000)
        ↓
RDS PostgreSQL
        ↓
Secrets Manager (API Keys)
        ↓
CloudWatch (Monitoring)
```

---

## Configuration Management

### Environment Variables (`.env`)
```
API Configuration:
- ANTHROPIC_API_KEY
- LLM_MODEL
- TEMPERATURE, MAX_TOKENS

Decision Thresholds:
- APPROVAL_CONFIDENCE_THRESHOLD
- REVIEW_CONFIDENCE_THRESHOLD

Server Configuration:
- API_HOST, API_PORT
- STREAMLIT_PORT
- DATABASE_URL

MCP Server Ports:
- APPLICANT_DB_PORT
- RISK_RULES_DB_PORT
- DECISION_SYNTHESIS_PORT
- NOTIFICATION_SYSTEM_PORT
```

---

## Monitoring and Observability

### Logs
- Application logs to console/file
- Request/response logging
- Error tracking

### Metrics
- Decision distribution
- Average processing time
- Average risk scores
- System health status

### Audit Trail
- Every decision logged with timestamp
- Factors influencing decision
- Agent outputs stored
- Compliance trail maintained

---

## Future Enhancements

1. **Multi-language Support**: Support for multiple languages
2. **Mobile App**: Native mobile application
3. **Advanced Analytics**: ML-based pattern detection
4. **Real-time Updates**: WebSocket for real-time notifications
5. **Custom Rules Engine**: User-defined decision rules
6. **Integration APIs**: Connect with banking systems
7. **Blockchain**: Immutable audit trail using blockchain
8. **Advanced Fraud Detection**: ML-based fraud detection

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Architecture Status**: Production Ready
