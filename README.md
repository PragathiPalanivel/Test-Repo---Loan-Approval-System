# Multi-Agent Agentic AI Loan Approval System

A sophisticated end-to-end Multi-Agent Agentic AI system for automating loan application analysis and approval decisions. This system integrates multiple specialized agents through a microservices architecture, providing fast, consistent, and auditable loan decisions.

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────┐
│              Streamlit Chatbot UI (Port 8501)           │
│  - Loan application form submission                     │
│  - Real-time decision display                           │
│  - Audit trail viewer                                   │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP REST
┌────────────────────────▼────────────────────────────────┐
│         FastAPI Microservice (Port 8000)                │
│  - /apply - Submit application                          │
│  - /status/{id} - Check status                          │
│  - /details/{id} - Get decision details                 │
│  - /audit-trail/{id} - View audit trail                │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│      LangGraph Orchestration Engine                     │
│  - Workflow state management                            │
│  - Agent routing and sequencing                         │
│  - Decision synthesis                                   │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼────────┐ ┌────▼──────────┐ ┌──▼──────────────┐
│   MCP Servers  │ │   Agents      │ │  Claude LLM     │
├────────────────┤ ├───────────────┤ ├─────────────────┤
│ ApplicantDB    │ │ Profile Agent │ │ Sonnet 4.6      │
│ RiskRulesDB    │ │ Risk Agent    │ │ (via API)       │
│ Decision       │ │ Decision Agent│ │                 │
│ Notification   │ │ Compliance    │ │                 │
└────────────────┘ └───────────────┘ └─────────────────┘
```

### Multi-Agent Workflow

```
Application Submitted
        ↓
Validate Input Data
        ↓
Applicant Profile Agent (via ApplicantDB MCP)
  ├─ Income Stability Score
  ├─ Employment Risk Assessment
  ├─ Credit History Analysis
  └─ Application Completeness Check
        ↓
Financial Risk Analysis Agent (via RiskRulesDB MCP)
  ├─ Debt-to-Income Ratio Calculation
  ├─ Credit Risk Level Assessment
  ├─ Loan Amount Risk Evaluation
  └─ Anomaly Detection
        ↓
Loan Decision Agent (via DecisionSynthesis MCP)
  ├─ Synthesize all inputs
  ├─ Apply business rules
  └─ Generate decision (Approve/Reject/Review)
        ↓
Compliance & Action Orchestrator (via NotificationSystem MCP)
  ├─ Log decision in audit trail
  ├─ Generate case ID
  ├─ Prepare notifications
  └─ Return final result
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Anthropic API key (for Claude Sonnet 4.6)
- pip package manager

### Installation

1. **Clone or navigate to project directory**:
```bash
cd /home/ubuntu/Desktop/Loan\ Approval\ System\ -\ Agentic\ AI
```

2. **Create virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
# Set ANTHROPIC_API_KEY=your_api_key_here
```

### Running the System

#### Option 1: Full Stack (Recommended for Development)

**Terminal 1 - FastAPI Microservice:**
```bash
python api/main.py
# Server running at http://localhost:8000
# API docs available at http://localhost:8000/docs
```

**Terminal 2 - Streamlit UI:**
```bash
streamlit run ui/app.py
# UI running at http://localhost:8501
```

#### Option 2: Docker Compose (Production-like)

```bash
docker-compose up -d
```

#### Option 3: Command-line Testing

```bash
python -c "
import asyncio
import json
from orchestration.workflow_graph import LoanApprovalOrchestrator
from config import get_settings

async def test():
    settings = get_settings()
    orchestrator = LoanApprovalOrchestrator(
        api_key=settings.anthropic_api_key,
        model=settings.llm_model
    )
    
    app_data = {
        'applicant_id': 'TEST001',
        'age': 35,
        'income': 60000,
        'employment_type': 'salaried',
        'credit_score': 720,
        'loan_amount': 150000,
        'tenure_months': 60,
        'existing_liabilities': 20000,
        'location': 'New York'
    }
    
    state = await orchestrator.process_application(app_data)
    print(json.dumps(state.to_dict(), indent=2))

asyncio.run(test())
"
```

## 📚 API Endpoints

### Submit Loan Application
```
POST /apply
Content-Type: application/json

{
  "applicant_id": "APPL001",
  "age": 35,
  "income": 60000,
  "employment_type": "salaried",
  "credit_score": 720,
  "loan_amount": 150000,
  "tenure_months": 60,
  "existing_liabilities": 20000,
  "location": "New York"
}

Response (200 OK):
{
  "application_id": "APP-A1B2C3D4E5F6",
  "applicant_id": "APPL001",
  "decision": "Approve",
  "risk_score": 35,
  "confidence_level": 0.82,
  "case_id": "CASE-X7Y8Z9W0",
  "explanation": "Strong financial profile with good credit...",
  "key_factors": ["Good credit history", "Healthy DTI ratio"],
  "timestamp": "2024-01-15T10:30:45Z"
}
```

### Get Application Status
```
GET /status/{application_id}

Response (200 OK):
{
  "application_id": "APP-A1B2C3D4E5F6",
  "status": "completed",
  "decision": "Approve",
  "confidence_level": 0.82,
  "timestamp": "2024-01-15T10:31:00Z"
}
```

### Get Detailed Decision
```
GET /details/{application_id}

Response includes:
- Application metadata
- Applicant profile assessment
- Financial risk analysis
- Decision reasoning
- Compliance details
```

### Get Audit Trail
```
GET /audit-trail/{application_id}

Returns complete decision audit trail with timestamps and details
```

### Get Statistics
```
GET /statistics

Returns:
- Total applications processed
- Decision distribution (Approve/Reject/Review)
- Average risk scores
- Average confidence levels
```

### Health Check
```
GET /health

Response (200 OK):
{
  "status": "healthy",
  "service": "Loan Approval System API",
  "version": "1.0.0"
}
```

## 📋 File Structure

```
loan-approval-system/
├── api/
│   ├── main.py              # FastAPI application
│   ├── models.py            # Request/response schemas
│   └── database.py          # SQLite database operations
├── mcp_servers/
│   ├── applicant_db.py      # Applicant profile MCP server
│   ├── risk_rules_db.py     # Financial risk analysis MCP server
│   ├── decision_synthesis.py # Decision aggregation MCP server
│   └── notification_system.py # Audit trail & notification MCP server
├── orchestration/
│   ├── workflow_graph.py    # LangGraph orchestration engine
│   └── state.py             # Workflow state management
├── ui/
│   └── app.py               # Streamlit chatbot interface
├── utils/
│   ├── prompts.py           # LLM prompts for agents
│   └── helpers.py           # Utility functions
├── tests/
│   ├── test_agents.py       # Agent tests
│   └── test_api.py          # API endpoint tests
├── data/
│   └── applications.db      # SQLite database (auto-created)
├── config.py                # Configuration management
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🧠 Agent Architecture

### 1. Applicant Profile Agent
**Responsibility**: Analyze applicant details and credit history
- Queries ApplicantDB MCP server
- Calculates income stability score (0-100)
- Assesses employment risk (low/medium/high)
- Summarizes credit history patterns
- Identifies incomplete application fields

**Output**:
```json
{
  "income_stability_score": 85,
  "employment_risk": "low",
  "credit_history_summary": "Consistent payment history...",
  "application_completeness_flags": [],
  "reasoning": "..."
}
```

### 2. Financial Risk Analysis Agent
**Responsibility**: Comprehensive financial risk assessment
- Queries RiskRulesDB MCP server
- Calculates debt-to-income ratio
- Classifies credit score risk
- Evaluates loan amount risk
- Detects anomalies in application data

**Output**:
```json
{
  "debt_to_income_ratio": 0.38,
  "credit_score_risk_level": "low",
  "loan_amount_risk": "medium",
  "anomalies_detected": [],
  "reasoning": "..."
}
```

### 3. Loan Decision Agent
**Responsibility**: Synthesize assessments into final decision
- Queries DecisionSynthesis MCP server
- Applies business rules and regulatory constraints
- Generates classification (Approve/Reject/Review)
- Calculates risk score and confidence level
- Provides clear decision explanation

**Output**:
```json
{
  "classification": "Approve",
  "risk_score": 35,
  "confidence_level": 82,
  "key_decision_factors": ["Good credit", "Stable income"],
  "explanation": "Strong financial profile...",
  "regulatory_flags": []
}
```

### 4. Compliance & Action Orchestrator Agent
**Responsibility**: Execute decision and maintain audit trail
- Queries NotificationSystem MCP server
- Logs decision with full audit trail
- Generates unique case ID
- Prepares notifications
- Ensures regulatory compliance

**Output**:
```json
{
  "action_taken": "Decision logged and applicant notified",
  "notification_sent": true,
  "case_id": "CASE-ABC123",
  "timestamp": "2024-01-15T10:30:45Z",
  "summary": "Loan approved for $150,000..."
}
```

## 🔄 Decision Flow Examples

### Scenario 1: Approval (Low Risk)
- Age: 35, Income: $60,000, Employment: Salaried (5 years)
- Credit Score: 750+, DTI Ratio: 0.35
- No anomalies detected
- **Decision**: ✅ Approve (Confidence: 85%)

### Scenario 2: Rejection (High Risk)
- Age: 28, Income: $25,000, Employment: Contract
- Credit Score: 580, DTI Ratio: 0.65
- Multiple anomalies detected
- **Decision**: ❌ Reject (Confidence: 90%)

### Scenario 3: Manual Review (Borderline)
- Age: 45, Income: $75,000, Employment: Self-employed (2 years)
- Credit Score: 680, DTI Ratio: 0.48
- Some concerning signals
- **Decision**: ⏳ Review (Confidence: 60%)

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Test Specific Agent
```bash
python -m pytest tests/test_agents.py -v -k "test_applicant_profile"
```

### Run API Tests
```bash
python -m pytest tests/test_api.py -v
```

### Manual API Testing with curl
```bash
# Submit application
curl -X POST http://localhost:8000/apply \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST001",
    "age": 35,
    "income": 60000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 150000,
    "tenure_months": 60,
    "existing_liabilities": 20000,
    "location": "New York"
  }'

# Check status
curl http://localhost:8000/status/APP-XXXXXX

# Get statistics
curl http://localhost:8000/statistics
```

## 🔐 Security Considerations

1. **API Authentication**: Add API key authentication in production
2. **Input Validation**: All inputs are validated using Pydantic models
3. **CORS Configuration**: Modify CORS settings for production deployment
4. **Database Security**: Use PostgreSQL in production instead of SQLite
5. **Environment Variables**: Store sensitive data in environment variables
6. **Audit Logging**: All decisions are logged in audit trail for compliance
7. **Rate Limiting**: Implement rate limiting for production API

## 📊 Performance & Scalability

### Current Capabilities
- **Processing Time**: ~5-15 seconds per application (dependent on API latency)
- **Concurrent Applications**: Limited by API connection pool
- **Database**: SQLite (MVP), upgradeable to PostgreSQL

### Production Recommendations
1. Use PostgreSQL for multi-user scenarios
2. Implement caching layer (Redis) for frequently accessed data
3. Add load balancing for API endpoints
4. Use async agents with connection pooling
5. Implement queue system for high-volume processing
6. Add monitoring and alerting (DataDog, New Relic)

## 🔧 Configuration

Edit `.env` to customize:
```env
# Anthropic API
ANTHROPIC_API_KEY=your_key_here
LLM_MODEL=claude-sonnet-4-20250514
TEMPERATURE=0.3
MAX_TOKENS=2000

# Decision Thresholds
APPROVAL_CONFIDENCE_THRESHOLD=0.75
REVIEW_CONFIDENCE_THRESHOLD=0.50

# Server Ports
API_PORT=8000
STREAMLIT_PORT=8501
APPLICANT_DB_PORT=8701
RISK_RULES_DB_PORT=8702
DECISION_SYNTHESIS_PORT=8703
NOTIFICATION_SYSTEM_PORT=8704

# Database
DATABASE_URL=sqlite:///data/applications.db
```

## 📖 Documentation

### For API Integration
See `api/models.py` for all request/response schemas

### For Agent Implementation
See `orchestration/workflow_graph.py` for orchestration logic

### For MCP Servers
See `mcp_servers/` directory for server implementations

### For UI Customization
See `ui/app.py` for Streamlit component customization

## 🚢 Deployment

### Docker Deployment
```bash
docker build -t loan-approval-system .
docker run -p 8000:8000 -p 8501:8501 loan-approval-system
```

### Cloud Deployment Options
- **AWS**: ECS/Fargate with RDS PostgreSQL
- **Google Cloud**: Cloud Run with Cloud SQL
- **Azure**: Container Instances with Azure SQL
- **Kubernetes**: Helm charts for orchestration

## 🤝 Contributing

1. Create feature branches for new features
2. Write tests for new functionality
3. Update documentation accordingly
4. Submit pull requests for review

## 📝 License

This project is proprietary and confidential.

## 🆘 Troubleshooting

### Connection Refused
- Ensure FastAPI is running on port 8000
- Check if port is already in use: `lsof -i :8000`

### API Key Error
- Verify ANTHROPIC_API_KEY in .env is correct
- Test API key: `curl -H "Authorization: Bearer YOUR_KEY" https://api.anthropic.com/v1/messages`

### Database Locked
- SQLite locks during concurrent writes
- Upgrade to PostgreSQL for production

### Slow Processing
- Check API latency to Anthropic
- Review LLM token usage in logs
- Consider reducing MAX_TOKENS or TEMPERATURE

## 📞 Support

For issues or questions:
1. Check logs for error messages
2. Review API documentation at http://localhost:8000/docs
3. Check audit trail for application decision history

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Powered by**: Anthropic Claude, LangGraph, FastAPI, Streamlit
