# Quick Start Guide - Multi-Agent Loan Approval System

Get up and running with the loan approval system in 5 minutes!

## ⚡ Fastest Setup (5 minutes)

### 1. Set Environment Variable
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Example
```bash
python example_usage.py
```

This will:
- ✅ Initialize the database
- ✅ Process 3 example loan applications
- ✅ Show decision results immediately
- ✅ Demonstrate all agent outputs

**Expected Output:**
```
🏦 Multi-Agent Loan Approval System - Example Usage
============================================

📋 Example 1: Approved Application
—————————————————————————————————————————
⏳ Processing... (This may take 10-15 seconds)
✅ Processing Complete!

Application ID: APP-ABC123...
Final Decision: Approve
Risk Score: 35.0/100
Confidence Level: 82.5%
```

---

## 🚀 Full System Setup (10 minutes)

### Step 1: Initial Setup
```bash
# Navigate to project directory
cd /home/ubuntu/Desktop/Loan\ Approval\ System\ -\ Agentic\ AI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your_key_here
```

### Step 2: Start API Server
**Terminal 1:**
```bash
python api/main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Step 3: Start Streamlit UI
**Terminal 2:**
```bash
streamlit run ui/app.py
```

You should see:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

### Step 4: Open in Browser
- **API Documentation**: http://localhost:8000/docs
- **Streamlit UI**: http://localhost:8501

---

## 💻 Using the Streamlit UI

### Submit a Loan Application
1. Open http://localhost:8501 in your browser
2. Fill in the loan application form:
   - Applicant ID: "APPL001"
   - Age: 35
   - Annual Income: $60,000
   - Employment Type: "salaried"
   - Credit Score: 720
   - Loan Amount: $150,000
   - Tenure: 60 months
   - Existing Liabilities: $20,000
   - Location: "New York"
3. Click "🚀 Submit Application"
4. View the decision result!

### Check Application History
- Navigate to "Application History" tab
- View all submitted applications
- Click "View Details" for complete analysis

### View Statistics
- Navigate to "Statistics" tab
- See decision distribution
- View average risk scores

---

## 📡 Using the API Directly

### 1. Submit Application
```bash
curl -X POST http://localhost:8000/apply \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APPL001",
    "age": 35,
    "income": 60000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 150000,
    "tenure_months": 60,
    "existing_liabilities": 20000,
    "location": "New York"
  }'
```

**Response:**
```json
{
  "application_id": "APP-A1B2C3D4E5F6",
  "applicant_id": "APPL001",
  "decision": "Approve",
  "risk_score": 35,
  "confidence_level": 0.82,
  "case_id": "CASE-X7Y8Z9W0",
  "explanation": "Strong financial profile...",
  "key_factors": ["Good credit history", "Healthy DTI ratio"],
  "timestamp": "2024-01-15T10:30:45Z"
}
```

### 2. Check Status
```bash
curl http://localhost:8000/status/APP-A1B2C3D4E5F6
```

### 3. Get Detailed Decision
```bash
curl http://localhost:8000/details/APP-A1B2C3D4E5F6
```

### 4. View Audit Trail
```bash
curl http://localhost:8000/audit-trail/APP-A1B2C3D4E5F6
```

### 5. Check System Statistics
```bash
curl http://localhost:8000/statistics
```

### 6. Health Check
```bash
curl http://localhost:8000/health
```

---

## 🐳 Docker Setup (Alternative)

### Using Docker Compose
```bash
# Create .env file
cp .env.example .env
# Edit .env and add ANTHROPIC_API_KEY

# Start services
docker-compose up -d

# Verify services
docker-compose ps
```

Access:
- API: http://localhost:8000
- UI: http://localhost:8501

Stop:
```bash
docker-compose down
```

---

## 🧪 Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_workflow.py::test_workflow_state_creation -v
```

---

## 🔍 Understanding Decision Results

### Decision Types

**✅ APPROVE**
- Low risk score (<40)
- Good credit score (700+)
- Healthy DTI ratio (<0.40)
- Stable employment
- **Action**: Auto-approved, applicant notified

**❌ REJECT**
- High risk score (>65)
- Poor credit score (<600)
- High DTI ratio (>0.60)
- **Action**: Auto-rejected, applicant notified with reason

**⏳ REVIEW**
- Borderline metrics
- Conflicting signals
- Risk score 40-65
- **Action**: Flagged for manual review

### Example Decision Factors
- ✓ Excellent credit history (750+)
- ✓ Stable employment (5+ years)
- ✓ Healthy debt-to-income ratio
- ✗ Poor credit history (<600)
- ✗ High loan-to-income ratio
- ✗ Recent employment change

---

## 📊 Test Data

### Use Pre-made Examples
```bash
python example_usage.py
```

This tests:
1. **Approved Case**: High income, good credit, low DTI
2. **Rejected Case**: Low income, poor credit, high DTI
3. **Review Case**: Self-employed, borderline metrics

### Create Custom Test Data
```python
from orchestration.workflow_graph import LoanApprovalOrchestrator
from config import get_settings
import asyncio

async def test():
    settings = get_settings()
    orchestrator = LoanApprovalOrchestrator(
        api_key=settings.anthropic_api_key
    )
    
    app_data = {
        "applicant_id": "CUSTOM001",
        "age": 40,
        "income": 80000,
        "employment_type": "salaried",
        "credit_score": 750,
        "loan_amount": 200000,
        "tenure_months": 60,
        "existing_liabilities": 30000,
        "location": "California"
    }
    
    state = await orchestrator.process_application(app_data)
    print(f"Decision: {state.final_decision}")
    print(f"Risk Score: {state.risk_score}")
    print(f"Confidence: {state.confidence_level}")

asyncio.run(test())
```

---

## 🔧 Troubleshooting

### Issue: "Cannot connect to API server"
**Solution**: Make sure FastAPI is running
```bash
# Terminal 1
python api/main.py
```

### Issue: "API key error"
**Solution**: Check your ANTHROPIC_API_KEY
```bash
# Verify key is set
echo $ANTHROPIC_API_KEY

# Or add to .env
ANTHROPIC_API_KEY=sk-ant-...
```

### Issue: "Port already in use"
**Solution**: Change port or kill existing process
```bash
# Check what's using port 8000
lsof -i :8000

# Or specify different port
API_PORT=8001 python api/main.py
```

### Issue: "Database locked"
**Solution**: The SQLite database has concurrent write conflicts
```bash
# Delete and recreate
rm data/applications.db
python api/main.py
```

---

## 📚 Next Steps

### Learn More
1. Read the full [README.md](README.md)
2. Check [API endpoints](#-using-the-api-directly)
3. Review agent architecture in README.md

### Customize
1. Edit prompts in `utils/prompts.py`
2. Modify decision thresholds in `.env`
3. Add more test cases to `tests/`

### Deploy
1. Build Docker image: `docker build -t loan-approval-system .`
2. Use docker-compose for multi-container setup
3. Deploy to cloud (AWS, GCP, Azure)

---

## 🆘 Getting Help

### Check Logs
```bash
# API logs
grep -i "error" api/main.py

# Database check
sqlite3 data/applications.db "SELECT COUNT(*) FROM applications;"

# API health
curl http://localhost:8000/health
```

### Debug Mode
```bash
# Enable debug logging
DEBUG=1 python api/main.py
```

### View API Docs
Visit: http://localhost:8000/docs
Interactive Swagger documentation with try-it-out feature

---

## ✅ Verification Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] ANTHROPIC_API_KEY set in `.env`
- [ ] Database initialized: `python api/main.py` (runs init)
- [ ] API server running: `python api/main.py`
- [ ] UI server running: `streamlit run ui/app.py`
- [ ] Can access http://localhost:8501
- [ ] Can submit application via UI
- [ ] Decision returned successfully

---

**Ready to go!** 🚀

For detailed documentation, see [README.md](README.md)
