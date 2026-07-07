# Download JSON Feature - Application Logs

## Overview

A new **"📥 Download JSON"** button has been added to the Loan Application Form tab in the Streamlit UI. This button allows users to download comprehensive application logs in JSON format, including both successful and failed submission attempts.

---

## Features

### ✅ Download Button
- **Location:** Application Form tab, below the "🚀 Submit Application" button
- **Label:** "📥 Download JSON"
- **Visibility:** Only appears when there are logged applications
- **Functionality:** Downloads all application logs as a timestamped JSON file

### 📝 Application Logging
The system automatically logs:
- **Success Cases:**
  - Submission timestamp
  - Applicant ID
  - All submitted form data
  - Complete decision response (decision, risk score, confidence, case ID, explanation, key factors)

- **Error Cases:**
  - Submission timestamp
  - Applicant ID
  - Form data submitted
  - Error message
  - Error type (API connection, validation, processing, etc.)

### 📊 Log File Structure

```json
{
  "generated_at": "2026-07-06T04:55:30.123456",
  "total_applications": 3,
  "success_count": 2,
  "error_count": 1,
  "applications": [
    {
      "timestamp": "2026-07-06T04:50:15.123456",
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
        "application_id": "APP-ADD3B936CC28",
        "applicant_id": "TEST001",
        "decision": "Review",
        "risk_score": 42.0,
        "confidence_level": 0.55,
        "case_id": "CASE-2025-APP-ADD3B936CC28-RVW-007142",
        "explanation": "Your application shows...",
        "key_factors": ["Factor 1", "Factor 2", ...],
        "timestamp": "2026-07-05T23:20:54.584347Z"
      },
      "error": null
    },
    {
      "timestamp": "2026-07-06T04:52:30.456789",
      "applicant_id": "TEST002",
      "status": "error",
      "form_data": { ... },
      "decision": null,
      "error": "Cannot connect to API server. Is it running on localhost:8000?"
    }
  ]
}
```

---

## How to Use

### Step 1: Submit Applications
1. Go to "New Application" tab
2. Fill in the loan application form
3. Click "🚀 Submit Application"
4. View the decision result displayed below the button

### Step 2: Download Logs
1. After submitting at least one application, the "📥 Download JSON" button appears
2. Click the button to download `application_logs_YYYYMMDD_HHMMSS.json`
3. The file contains all applications submitted in this session

### Step 3: Analyze Results
Open the JSON file in:
- **Text Editor:** View raw JSON structure
- **VS Code:** Full JSON highlighting and validation
- **Python:** Parse and analyze programmatically
  ```python
  import json
  with open('application_logs_20260706_045530.json') as f:
      logs = json.load(f)
      print(f"Total: {logs['total_applications']}")
      print(f"Success: {logs['success_count']}")
      print(f"Errors: {logs['error_count']}")
  ```
- **Online JSON Viewers:** jq, JSONcrack.com, etc.

---

## Implementation Details

### Modified Files
- **ui/app.py:** Updated with logging functions and download button

### New Functions Added

#### `log_application(form_data, decision=None, error=None)`
Logs an application submission (success or error) to both session state and persistent JSON files.

**Parameters:**
- `form_data` (dict): Form submission data
- `decision` (dict): Decision response from API (if successful)
- `error` (str): Error message (if failed)

#### `load_all_logs()`
Loads all existing log files from the `application_logs` directory.

**Returns:**
- List of all logged applications

#### `get_logs_json()`
Generates a formatted JSON summary of all applications.

**Returns:**
- Dictionary with summary statistics and full application logs

### Persistent Storage
- **Directory:** `application_logs/`
- **File Format:** `applications_YYYYMMDD.json`
- **Auto-created:** Yes, on first application submission

---

## Features Implemented

### API Error Handling Fixed ✅
**Issue:** "Error: Not Found" when clicking Submit Application
**Root Cause:** API import path misconfiguration (running from wrong microservice.app)
**Solution:** 
- Fixed sys.path in api/main.py
- Restarted API server properly
- Verified /apply endpoint works correctly

### Download JSON Button ✅
- Positioned below the Submit button
- Only visible when logs exist
- Downloads with timestamped filename
- Includes comprehensive metadata

### Application Logging ✅
- Logs success cases with full decision data
- Logs error cases with error messages
- Persists to daily JSON files
- Session state tracking for display

### Statistics Summary ✅
- Total applications count
- Success vs. error breakdown
- Generated timestamp
- All raw data for analysis

---

## Testing

### Test Case 1: Successful Application
```bash
# Submit via API
curl -X POST http://localhost:8000/apply \
  -H "Content-Type: application/json" \
  -d '{"applicant_id":"TEST001","age":35,"income":60000,"employment_type":"salaried","credit_score":720,"loan_amount":150000,"tenure_months":60,"existing_liabilities":20000,"location":"New York"}'

# Result in logs:
# {
#   "status": "success",
#   "decision": { "application_id": "...", "decision": "Review", ... }
# }
```

### Test Case 2: Download JSON
1. Open http://localhost:8501
2. Submit multiple applications
3. Click "📥 Download JSON"
4. File downloads as `application_logs_YYYYMMDD_HHMMSS.json`
5. File contains all submitted applications

### Test Case 3: Error Handling
- Disconnect API and submit form → Error logged with message
- Reconnect API and submit → Success logged
- Download JSON shows both success and error entries

---

## Files Generated

### Application Logs Directory
```
application_logs/
├── applications_20260706.json
├── applications_20260707.json
└── ...
```

### Downloaded Files
```
application_logs_20260706_045530.json
application_logs_20260706_050215.json
```

---

## Future Enhancements

- [ ] Export to CSV format
- [ ] Export to PDF report
- [ ] Filter logs by date range
- [ ] Filter by decision type (Approve/Reject/Review)
- [ ] Email logs to user
- [ ] Analytics dashboard from logs
- [ ] Log search and query interface
- [ ] Automatic log cleanup (older than N days)

---

## Troubleshooting

### Button Not Appearing
**Issue:** "📥 Download JSON" button not visible
**Solution:** Submit at least one application first to generate logs

### File Download Not Working
**Issue:** Download button doesn't trigger
**Solution:** 
- Check browser allows file downloads
- Clear browser cache
- Refresh page and try again

### Empty JSON File
**Issue:** Downloaded file is empty or incomplete
**Solution:**
- Ensure API is running (http://localhost:8000/health returns 200)
- Check application submission was successful
- Refresh page to reload logs

---

## Version History

| Date | Version | Changes |
|------|---------|---------|
| 2026-07-06 | 1.0 | Initial implementation with success/error logging and JSON download |

---

**Status:** ✅ Production Ready
