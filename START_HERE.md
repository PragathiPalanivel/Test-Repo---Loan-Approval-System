# 🏦 Multi-Agent Loan Approval System - START HERE

Welcome! This is a complete, production-ready Multi-Agent Agentic AI system for automating loan approval decisions. Let's get you started quickly.

---

## ⚡ Super Quick Start (5 minutes)

### 1. Install & Configure
```bash
# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 2. See It In Action
```bash
# Run the example with 3 test cases
python example_usage.py
```

You'll see:
- ✅ One application approved
- ❌ One application rejected  
- ⏳ One application flagged for review

**That's it!** The system works end-to-end.

---

## 🚀 Full System (10 minutes)

Want to use the web interface?

**Terminal 1:**
```bash
python api/main.py
# Runs on http://localhost:8000
```

**Terminal 2:**
```bash
streamlit run ui/app.py
# Opens automatically at http://localhost:8501
```

Now you can:
- 📝 Submit applications via web form
- 📊 View real-time decisions
- 📋 Check application history
- 📈 See system statistics

---

## 📖 Documentation

Pick what you need:

| Document | Time | What's Inside |
|----------|------|---------------|
| **[INDEX.md](INDEX.md)** | 5 min | File index & quick reference |
| **[QUICKSTART.md](QUICKSTART.md)** | 10 min | Setup & usage guide |
| **[README.md](README.md)** | 20 min | Complete documentation |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | 30 min | Technical deep dive |
| **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** | 5 min | What was built |

---

## 🎯 How It Works

```
You Submit Application
        ↓
[1] PROFILE AGENT
    Analyzes income, employment, credit history
        ↓
[2] RISK AGENT
    Calculates DTI, evaluates financial risk
        ↓
[3] DECISION AGENT
    Synthesizes → Approve / Reject / Review
        ↓
[4] COMPLIANCE AGENT
    Logs decision, creates audit trail
        ↓
Final Decision Result
```

Each agent uses Claude Sonnet to make intelligent decisions based on the loan data.

---

## 🧪 Testing the API

### Submit a Loan Application
```bash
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
```

### Check Status
```bash
curl http://localhost:8000/status/APP-XXXXX
```

### View Decision Details
```bash
curl http://localhost:8000/details/APP-XXXXX
```

### See Everything
Visit: http://localhost:8000/docs for interactive API documentation

---

## 📁 What You Get

**32 Files, 4,800+ Lines of Code**

- ✅ 4 Specialized Agents
- ✅ 4 MCP Servers
- ✅ FastAPI REST API
- ✅ Streamlit Web UI
- ✅ SQLite Database
- ✅ Complete Test Suite
- ✅ Docker Support
- ✅ 2,500+ Lines of Documentation

---

## 🔄 Common Tasks

### Run Tests
```bash
pytest tests/ -v
```

### Use Docker
```bash
docker-compose up
# Access API at http://localhost:8000
# Access UI at http://localhost:8501
```

### Check API Health
```bash
curl http://localhost:8000/health
```

### View System Stats
```bash
curl http://localhost:8000/statistics
```

---

## 💡 Decision Examples

### ✅ APPROVE
- Age: 35, Income: $75K, Credit: 750
- Employment: Salaried (5+ years)
- DTI: 0.35, No anomalies
- **Decision**: Approve (82% confidence)

### ❌ REJECT
- Age: 28, Income: $25K, Credit: 580
- Employment: Contract
- DTI: 0.65, Multiple anomalies
- **Decision**: Reject (90% confidence)

### ⏳ REVIEW
- Age: 45, Income: $70K, Credit: 680
- Employment: Self-employed (2 years)
- DTI: 0.48, Some concerns
- **Decision**: Review (60% confidence)

---

## 🛠️ Quick Reference

| Task | Command |
|------|---------|
| Install | `pip install -r requirements.txt` |
| Set API Key | `export ANTHROPIC_API_KEY="key"` |
| Example Run | `python example_usage.py` |
| Start API | `python api/main.py` |
| Start UI | `streamlit run ui/app.py` |
| Run Tests | `pytest tests/ -v` |
| Docker | `docker-compose up` |
| API Docs | http://localhost:8000/docs |
| Web UI | http://localhost:8501 |

---

## ❓ Troubleshooting

**"Cannot connect to API"**
→ Make sure `python api/main.py` is running in another terminal

**"API key error"**
→ Check: `echo $ANTHROPIC_API_KEY` (should print your key)

**"Port already in use"**
→ Change port or kill existing process: `lsof -i :8000`

**"Need more help?"**
→ See QUICKSTART.md troubleshooting section

---

## 📚 Project Structure

```
├── api/              # REST API (FastAPI)
├── mcp_servers/      # Data services (MCP)
├── orchestration/    # Workflow engine (LangGraph)
├── ui/               # Web interface (Streamlit)
├── utils/            # Helper functions
├── tests/            # Test suite
├── README.md         # Full documentation
├── QUICKSTART.md     # Quick start guide
└── ARCHITECTURE.md   # Technical details
```

---

## ✨ Key Features

✅ **Multi-Agent System**: 4 specialized agents working together
✅ **Intelligent Decisions**: Risk scoring and confidence calculations
✅ **Complete Audit Trail**: All decisions logged for compliance
✅ **RESTful API**: 8 endpoints for integration
✅ **Web Interface**: Streamlit UI for easy use
✅ **Production Ready**: Docker, error handling, monitoring ready
✅ **Well Documented**: 2,500+ lines of documentation

---

## 🎯 Next Steps

1. **Now**: Run `python example_usage.py` to see it work
2. **Next**: Start the API and UI (`python api/main.py` + `streamlit run ui/app.py`)
3. **Then**: Read QUICKSTART.md for detailed setup
4. **Finally**: Review ARCHITECTURE.md for technical details

---

## 📞 Need Help?

- **Quick answers**: See the [INDEX.md](INDEX.md) quick reference
- **Setup issues**: Check [QUICKSTART.md](QUICKSTART.md) troubleshooting
- **Technical questions**: Review [ARCHITECTURE.md](ARCHITECTURE.md)
- **API usage**: Visit http://localhost:8000/docs (when running)

---

## 🎉 You're Ready!

The system is complete and ready to use. Start with:

```bash
python example_usage.py
```

Then explore the web interface or API. Enjoy! 🚀

---

**Questions?** Check the documentation above or review the code comments throughout the project.

**Version**: 1.0.0 | **Status**: Production Ready ✅
