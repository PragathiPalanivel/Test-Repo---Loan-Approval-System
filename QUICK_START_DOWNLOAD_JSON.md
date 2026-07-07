# Quick Start: Download JSON Feature

## 🎯 What's New?

A **"📥 Download JSON"** button on the Application Form tab allows you to download application logs (both success and error cases) as a timestamped JSON file.

---

## ⚡ Quick Steps

### 1️⃣ Open the UI
```
http://localhost:8501
```

### 2️⃣ Submit Applications
- Go to **"New Application"** tab
- Fill in the form with applicant details
- Click **"🚀 Submit Application"**
- View results below the button

### 3️⃣ Download Logs
- After 1st submission, **"📥 Download JSON"** button appears
- Click to download `application_logs_YYYYMMDD_HHMMSS.json`
- File contains all submitted applications

### 4️⃣ Analyze Results
Open the JSON file to see:
- ✅ Success cases with full decision data
- ❌ Error cases with error messages
- 📊 Statistics summary (total, success, error counts)

---

## 📊 Log File Contents

```json
{
  "generated_at": "ISO timestamp",
  "total_applications": 5,
  "success_count": 4,
  "error_count": 1,
  "applications": [
    {
      "timestamp": "ISO timestamp",
      "applicant_id": "TEST001",
      "status": "success",
      "form_data": {
        "applicant_id": "TEST001",
        "age": 35,
        "income": 60000,
        "employment_type": "salaried",
        "credit_score": 720,
        "loan_amount": 150000,
        "tenure_months": 60,
        "existing_liabilities": 20000,
        "location": "New York"
      },
      "decision": {
        "application_id": "APP-XXX",
        "decision": "Review",
        "risk_score": 42.0,
        "confidence_level": 0.55,
        "case_id": "CASE-XXX",
        "explanation": "Full explanation...",
        "key_factors": ["Factor 1", "Factor 2", ...]
      },
      "error": null
    },
    {
      "timestamp": "ISO timestamp",
      "applicant_id": "TEST002",
      "status": "error",
      "form_data": { ... },
      "decision": null,
      "error": "API connection error"
    }
  ]
}
```

---

## 🔧 Implementation Details

### Files Modified
- **ui/app.py** — Added logging and download button

### New Functions
- `log_application()` — Logs success/error cases
- `load_all_logs()` — Loads existing logs
- `get_logs_json()` — Generates JSON summary

### Storage
- **In-Memory:** `st.session_state.application_logs[]`
- **Disk:** `application_logs/applications_YYYYMMDD.json`
- **Download:** User receives `application_logs_YYYYMMDD_HHMMSS.json`

---

## ✨ Use Cases

### Track Application Results
Download logs to review all submissions in one place

### Audit Trail
Keep a timestamped record of all decisions made

### Analysis
Export data for further analysis in Python, Excel, etc.

### Troubleshooting
Identify errors and diagnose API issues

### Compliance
Maintain records of all loan application decisions

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Button not showing | Submit at least one application first |
| Empty download | Refresh page and ensure API is running |
| API error on submit | Check http://localhost:8000/health returns 200 |
| File won't open | Ensure JSON reader supports UTF-8 encoding |

---

## 🚀 Next Steps

1. **Test It Out**
   - Submit 2-3 test applications
   - Download the JSON log file
   - Open in your favorite editor

2. **Analyze**
   - Review decision explanations
   - Check risk scores and confidence levels
   - Identify patterns in approvals/rejections

3. **Integrate**
   - Use the JSON data in Excel/Sheets
   - Build dashboards from the data
   - Automate report generation

---

**Status:** ✅ Ready to Use
