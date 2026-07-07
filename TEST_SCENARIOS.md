# Test Scenarios - Decision Logic

**Date:** 2026-07-06  
**Version:** 1.0

Use these test profiles to verify the three decision paths work correctly.

---

## 🟢 APPROVAL SCENARIO 1: Excellent Profile

**Expected Decision:** APPROVE

```json
{
  "applicant_id": "EXCELLENT_001",
  "age": 40,
  "income": 120000,
  "employment_type": "salaried",
  "credit_score": 800,
  "loan_amount": 100000,
  "tenure_months": 60,
  "existing_liabilities": 5000,
  "location": "New York"
}
```

**Analysis:**
- Credit Score: 800 ✅ (> 700)
- DTI: (100000/60 + 5000/12) / (120000/12) = 16.8% ✅ (< 50%)
- Employment: Salaried ✅ (Low risk)
- Loan/Income: 0.83x ✅ (< 2.5x)
- Age: 40 ✅ (> 21)

**Expected Output:** 🟢 **APPROVE** with 85%+ confidence

---

## 🟢 APPROVAL SCENARIO 2: Good Profile (Your APPL002)

**Expected Decision:** APPROVE

```json
{
  "applicant_id": "APPL002",
  "age": 35,
  "income": 80000,
  "employment_type": "salaried",
  "credit_score": 810,
  "loan_amount": 90000,
  "tenure_months": 50,
  "existing_liabilities": 0,
  "location": "New York"
}
```

**Analysis:**
- Credit Score: 810 ✅ (> 700)
- DTI: (90000/50 + 0/12) / (80000/12) = 27% ✅ (< 50%)
- Employment: Salaried ✅ (Low risk)
- Loan/Income: 1.125x ✅ (< 2.5x)
- Age: 35 ✅ (> 21)

**Expected Output:** 🟢 **APPROVE** with 90%+ confidence

---

## 🟢 APPROVAL SCENARIO 3: Solid Profile

**Expected Decision:** APPROVE

```json
{
  "applicant_id": "SOLID_001",
  "age": 32,
  "income": 95000,
  "employment_type": "salaried",
  "credit_score": 750,
  "loan_amount": 120000,
  "tenure_months": 72,
  "existing_liabilities": 10000,
  "location": "Boston"
}
```

**Analysis:**
- Credit Score: 750 ✅ (> 700)
- DTI: (120000/72 + 10000/12) / (95000/12) = 25% ✅ (< 50%)
- Employment: Salaried ✅ (Low risk)
- Loan/Income: 1.26x ✅ (< 2.5x)
- Age: 32 ✅ (> 21)

**Expected Output:** 🟢 **APPROVE** with 85%+ confidence

---

## 🟡 REVIEW SCENARIO 1: Borderline Credit

**Expected Decision:** REVIEW

```json
{
  "applicant_id": "REVIEW_001",
  "age": 38,
  "income": 70000,
  "employment_type": "salaried",
  "credit_score": 675,
  "loan_amount": 100000,
  "tenure_months": 60,
  "existing_liabilities": 15000,
  "location": "Chicago"
}
```

**Analysis:**
- Credit Score: 675 ⏳ (600-699 range)
- DTI: (100000/60 + 15000/12) / (70000/12) = 43% ⏳ (< 50% but moderate)
- Employment: Salaried ✅ (Low risk)
- Loan/Income: 1.43x ✅ (< 2.5x)

**Expected Output:** 🟡 **REVIEW** with 60-70% confidence

---

## 🟡 REVIEW SCENARIO 2: High DTI

**Expected Decision:** REVIEW

```json
{
  "applicant_id": "REVIEW_002",
  "age": 33,
  "income": 55000,
  "employment_type": "self_employed",
  "credit_score": 720,
  "loan_amount": 80000,
  "tenure_months": 60,
  "existing_liabilities": 20000,
  "location": "Los Angeles"
}
```

**Analysis:**
- Credit Score: 720 ✅ (> 700)
- DTI: (80000/60 + 20000/12) / (55000/12) = 63% ⏳ (0.50-0.75 range)
- Employment: Self-employed ⏳ (Medium risk, but income sufficient)
- Loan/Income: 1.45x ✅ (< 2.5x)

**Expected Output:** 🟡 **REVIEW** with 55-65% confidence

---

## 🟡 REVIEW SCENARIO 3: Multiple Concerns

**Expected Decision:** REVIEW

```json
{
  "applicant_id": "REVIEW_003",
  "age": 29,
  "income": 65000,
  "employment_type": "contract",
  "credit_score": 680,
  "loan_amount": 110000,
  "tenure_months": 60,
  "existing_liabilities": 25000,
  "location": "Seattle"
}
```

**Analysis:**
- Credit Score: 680 ⏳ (600-699 range)
- DTI: (110000/60 + 25000/12) / (65000/12) = 52% ⏳ (0.50-0.75 range)
- Employment: Contract ⏳ (Medium risk)
- Loan/Income: 1.69x ⏳ (Moderate)

**Expected Output:** 🟡 **REVIEW** with 50-60% confidence

---

## 🔴 REJECTION SCENARIO 1: Low Credit Score

**Expected Decision:** REJECT

```json
{
  "applicant_id": "REJECT_001",
  "age": 35,
  "income": 55000,
  "employment_type": "salaried",
  "credit_score": 580,
  "loan_amount": 80000,
  "tenure_months": 60,
  "existing_liabilities": 20000,
  "location": "Miami"
}
```

**Analysis:**
- Credit Score: 580 ❌ (< 600 - automatic rejection)
- DTI: (80000/60 + 20000/12) / (55000/12) = 57%
- Employment: Salaried ✅

**Expected Output:** 🔴 **REJECT** with 95%+ confidence

---

## 🔴 REJECTION SCENARIO 2: High DTI Ratio

**Expected Decision:** REJECT

```json
{
  "applicant_id": "REJECT_002",
  "age": 28,
  "income": 40000,
  "employment_type": "salaried",
  "credit_score": 720,
  "loan_amount": 120000,
  "tenure_months": 60,
  "existing_liabilities": 30000,
  "location": "Denver"
}
```

**Analysis:**
- Credit Score: 720 ✅ (> 700)
- DTI: (120000/60 + 30000/12) / (40000/12) = 87% ❌ (> 75% - rejection trigger)
- Employment: Salaried ✅

**Expected Output:** 🔴 **REJECT** with 90%+ confidence

---

## 🔴 REJECTION SCENARIO 3: Excessive Loan Amount

**Expected Decision:** REJECT

```json
{
  "applicant_id": "REJECT_003",
  "age": 42,
  "income": 50000,
  "employment_type": "salaried",
  "credit_score": 700,
  "loan_amount": 200000,
  "tenure_months": 84,
  "existing_liabilities": 0,
  "location": "Phoenix"
}
```

**Analysis:**
- Credit Score: 700 ✅ (Minimum)
- DTI: (200000/84 + 0/12) / (50000/12) = 57%
- Loan/Income: 4.0x ❌ (> 3.5x - rejection trigger)
- Employment: Salaried ✅

**Expected Output:** 🔴 **REJECT** with 92%+ confidence

---

## 🔴 REJECTION SCENARIO 4: Seasonal Employment + High Risk

**Expected Decision:** REJECT

```json
{
  "applicant_id": "REJECT_004",
  "age": 31,
  "income": 45000,
  "employment_type": "seasonal",
  "credit_score": 650,
  "loan_amount": 100000,
  "tenure_months": 60,
  "existing_liabilities": 40000,
  "location": "Portland"
}
```

**Analysis:**
- Credit Score: 650 ⏳ (Fair, not rejection on own)
- DTI: (100000/60 + 40000/12) / (45000/12) = 103% ❌ (Very high)
- Employment: Seasonal ❌ (High employment risk)
- Loan/Income: 2.22x ✅

**Expected Output:** 🔴 **REJECT** with 90%+ confidence (DTI + employment)

---

## 📊 Quick Reference Table

| Profile | Credit | DTI | Employment | Decision | Reason |
|---------|--------|-----|------------|----------|--------|
| Excellent | 800 | 17% | Salaried | 🟢 APPROVE | All excellent |
| Good | 810 | 27% | Salaried | 🟢 APPROVE | Strong profile |
| Solid | 750 | 25% | Salaried | 🟢 APPROVE | All strong |
| BorderlineCredit | 675 | 43% | Salaried | 🟡 REVIEW | Fair credit |
| HighDTI | 720 | 63% | Self-emp | 🟡 REVIEW | High DTI |
| MultipleConcerns | 680 | 52% | Contract | 🟡 REVIEW | Multiple flags |
| LowCredit | 580 | 57% | Salaried | 🔴 REJECT | Credit < 600 |
| HighDTI | 720 | 87% | Salaried | 🔴 REJECT | DTI > 75% |
| ExcessiveLoan | 700 | 57% | Salaried | 🔴 REJECT | Loan > 3.5x |
| SeasonalRisk | 650 | 103% | Seasonal | 🔴 REJECT | DTI + seasonal |

---

## 🧪 Testing Workflow

1. **Copy each JSON** from above scenarios
2. **Submit via UI or API:**
   ```bash
   curl -X POST http://localhost:8000/apply \
     -H "Content-Type: application/json" \
     -d '{...paste scenario JSON...}'
   ```
3. **Verify Decision** matches expected outcome
4. **Check Explanation** makes sense for the profile
5. **Download Logs** to verify JSON recording

---

## ✅ Validation Checklist

For each test:
- [ ] Decision matches expected (Approve/Reject/Review)
- [ ] Risk Score is reasonable (0-100 scale)
- [ ] Confidence Level makes sense (higher for clear decisions)
- [ ] Explanation is clear and relevant
- [ ] Key Factors listed are accurate
- [ ] JSON logs properly record the decision

---

**Version:** 1.0  
**Last Updated:** 2026-07-06  
**Status:** Ready for Testing
