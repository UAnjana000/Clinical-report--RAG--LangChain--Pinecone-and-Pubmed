# DeepCare Clinical Reference Specification

> All values are **illustrative estimates** for decision-support purposes only.  
> They are not substitutes for lab-specific reference intervals or clinical judgement.  
> Source confidence is tagged per row: `sourced` (established guideline) | `standard` (widely accepted) | `estimate` (project default).

---

## §1 — Reference Ranges

Sex scope values: `M` = male, `F` = female, `any` = sex-independent.  
`null` in low/high = no lower/upper threshold (flag only the bounded side).

### CBC (Complete Blood Count)

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| Hemoglobin | g/dL | 13.0 | 17.0 | M | sourced | |
| Hemoglobin | g/dL | 12.0 | 15.0 | F | sourced | |
| RBC | 10^6/µL | 4.5 | 5.9 | M | standard | |
| RBC | 10^6/µL | 4.0 | 5.2 | F | standard | |
| WBC | /µL | 4500 | 11000 | any | sourced | |
| Platelets | /µL | 150000 | 400000 | any | sourced | |
| Hematocrit | % | 40.0 | 54.0 | M | standard | |
| Hematocrit | % | 36.0 | 48.0 | F | standard | |
| MCV | fL | 80.0 | 100.0 | any | standard | |
| MCH | pg | 27.0 | 33.0 | any | standard | |
| MCHC | g/dL | 32.0 | 36.0 | any | standard | |

### Lipid Profile

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| Total cholesterol | mg/dL | — | 200.0 | any | sourced | 200–239 borderline, ≥240 high |
| LDL | mg/dL | — | 100.0 | any | sourced | 100–129 near-optimal, 130–159 borderline, ≥190 very high |
| HDL | mg/dL | 40.0 | — | any | sourced | Flag low if <40; ≥60 protective |
| Triglycerides | mg/dL | — | 150.0 | any | sourced | 150–199 borderline, ≥500 very high |
| VLDL | mg/dL | — | 30.0 | any | standard | |

### HbA1c & Glucose

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| HbA1c | % | — | 5.7 | any | sourced | 5.7–6.4 prediabetes, ≥6.5 diabetes |
| Fasting plasma glucose | mg/dL | 70.0 | 100.0 | any | sourced | 100–125 prediabetes, ≥126 diabetes |

### Thyroid

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| TSH | mIU/L | 0.4 | 4.5 | any | sourced | High → hypothyroid risk; low → hyperthyroid risk |
| Free T4 | ng/dL | 0.8 | 1.8 | any | sourced | |
| Free T3 | pg/mL | 2.3 | 4.2 | any | sourced | |

### Liver Function Tests (LFT)

| Analyte | Unit | Low | High | Sex | Confidence |
|---|---|---|---|---|---|
| ALT (SGPT) | U/L | 7.0 | 40.0 | any | sourced |
| AST (SGOT) | U/L | 10.0 | 40.0 | any | sourced |
| ALP | U/L | 44.0 | 147.0 | any | sourced |
| GGT | U/L | 0.0 | 50.0 | any | sourced |
| Total bilirubin | mg/dL | 0.1 | 1.2 | any | sourced |
| Direct bilirubin | mg/dL | 0.0 | 0.3 | any | sourced |
| Albumin | g/dL | 3.5 | 5.0 | any | sourced |
| Total protein | g/dL | 6.0 | 8.3 | any | sourced |

### Kidney Function Tests (KFT)

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| Creatinine | mg/dL | 0.7 | 1.3 | M | sourced | |
| Creatinine | mg/dL | 0.6 | 1.1 | F | sourced | |
| Blood urea nitrogen (BUN) | mg/dL | 7.0 | 20.0 | any | sourced | |
| eGFR | mL/min/1.73m² | 90.0 | — | any | sourced | Flag low if <90; <60 suggests CKD |
| Uric acid | mg/dL | 3.4 | 7.0 | M | standard | |
| Uric acid | mg/dL | 2.4 | 6.0 | F | standard | |
| Sodium | mmol/L | 135.0 | 145.0 | any | standard | |
| Potassium | mmol/L | 3.5 | 5.1 | any | standard | |

### Iron Studies & B12

| Analyte | Unit | Low | High | Sex | Confidence | Notes |
|---|---|---|---|---|---|---|
| Ferritin | ng/mL | 30.0 | 400.0 | M | standard | Iron deficiency typically <30 |
| Ferritin | ng/mL | 13.0 | 150.0 | F | standard | |
| Vitamin B12 | pg/mL | 200.0 | 900.0 | any | standard | Deficiency <200 |

---

## §2 — Disease Knowledge Graph

Nine conditions with their marker directions, symptom keywords, recommended tests, and referring specialist.  
Abnormality engine flags analytes vs §1 ranges; ranking engine uses marker direction matches to compute scores.

### Blend weights for ranking (pure Python — `ai/logic/ranking.py`)
- **MARKER_WEIGHT = 0.6** — fraction of disease markers matching abnormal findings
- **SYMPTOM_WEIGHT = 0.2** — fraction of disease symptoms confirmed by questionnaire answers
- **EVIDENCE_WEIGHT = 0.2** — normalized RAG score from Pinecone

---

### 1. Iron Deficiency Anemia
- **Specialist:** Hematologist
- **Markers:** Hemoglobin ↓, MCV ↓, MCH ↓, Ferritin ↓
- **Symptoms:** fatigue, dizziness, pallor, breathlessness, cold extremities, brittle nails
- **Recommended tests:** CBC, Ferritin, Iron Studies (Fe/TIBC)

### 2. Vitamin B12 Deficiency
- **Specialist:** Physician / Hematologist
- **Markers:** Vitamin B12 ↓, MCV ↑, Hemoglobin ↓
- **Symptoms:** fatigue, tingling/numbness, memory issues, glossitis
- **Recommended tests:** Vitamin B12, CBC, Folate

### 3. Hypothyroidism
- **Specialist:** Endocrinologist
- **Markers:** TSH ↑, Free T4 ↓
- **Symptoms:** cold intolerance, weight gain, fatigue, dry skin, constipation
- **Recommended tests:** Thyroid Profile (T3/T4/TSH), anti-TPO

### 4. Hyperthyroidism
- **Specialist:** Endocrinologist
- **Markers:** TSH ↓, Free T4 ↑, Free T3 ↑
- **Symptoms:** heat intolerance, weight loss, palpitations, anxiety, tremor
- **Recommended tests:** Thyroid Profile (T3/T4/TSH), anti-TPO/TRAb

### 5. Type 2 Diabetes
- **Specialist:** Endocrinologist / Diabetologist
- **Markers:** HbA1c ↑, Fasting plasma glucose ↑
- **Symptoms:** increased thirst, frequent urination, fatigue, blurred vision
- **Recommended tests:** HbA1c, Fasting Blood Sugar, OGTT

### 6. Prediabetes
- **Specialist:** Physician / Endocrinologist
- **Markers:** HbA1c ↑, Fasting plasma glucose ↑
- **Symptoms:** usually asymptomatic
- **Recommended tests:** HbA1c, Fasting Blood Sugar

### 7. Dyslipidemia
- **Specialist:** Cardiologist / Physician
- **Markers:** LDL ↑, Total cholesterol ↑, Triglycerides ↑, HDL ↓
- **Symptoms:** usually asymptomatic
- **Recommended tests:** Lipid Profile

### 8. Chronic Kidney Disease (CKD)
- **Specialist:** Nephrologist
- **Markers:** Creatinine ↑, eGFR ↓, Blood urea nitrogen (BUN) ↑
- **Symptoms:** edema, fatigue, reduced urine output, high BP
- **Recommended tests:** Kidney Function Test, eGFR, urine ACR

### 9. Liver Dysfunction / NAFLD
- **Specialist:** Hepatologist / Gastroenterologist
- **Markers:** ALT (SGPT) ↑, AST (SGOT) ↑, ALP ↑, Total bilirubin ↑, Albumin ↓
- **Symptoms:** often asymptomatic, fatigue, RUQ discomfort, jaundice (advanced)
- **Recommended tests:** Liver Function Test, abdominal ultrasound, viral hepatitis panel

---

## §3 — Questionnaire Branches

Rule-driven in `ai/logic/questionnaire.py`. A branch fires when **any** of its match pairs appears in the abnormal findings. LLM may only rephrase wording — it never decides which branch fires.

| Branch | Fires when | Questions |
|---|---|---|
| Low hemoglobin | Hemoglobin ↓ | Persistent fatigue? / Dizzy or lightheaded? / Shortness of breath? / Duration of symptoms? / (Female) Heavy menstrual bleeding? / Blood in stool? |
| High TSH | TSH ↑ | Often feel cold? / Unexplained weight gain? / Persistent tiredness? / Dry skin or hair? / Constipation? |
| Low TSH / high T4 | TSH ↓ OR Free T4 ↑ | Palpitations? / Heat intolerance? / Unexplained weight loss? / Anxiety or tremor? |
| High HbA1c / glucose | HbA1c ↑ OR Fasting plasma glucose ↑ | Increased thirst? / Frequent urination? / Blurred vision? / Family history of diabetes? / Recent unexplained weight change? |
| High LDL / cholesterol | LDL ↑ OR Total cholesterol ↑ | Family history of heart disease? / Do you smoke? / Activity level? / Fried/fatty diet? / Chest discomfort on exertion? |
| High creatinine / low eGFR | Creatinine ↑ OR eGFR ↓ | Swelling in feet/face? / Change in urine frequency or foaming? / History of high BP? / History of diabetes? |
| High liver enzymes | ALT ↑ OR AST ↑ OR ALP ↑ | Alcohol intake? / Current medications/supplements? / Recent jaundice? / Abdominal pain? |
| Low B12 / high MCV | Vitamin B12 ↓ OR MCV ↑ | Numbness or tingling? / Vegetarian/vegan diet? / Memory or concentration problems? / Balance issues? |
| High triglycerides | Triglycerides ↑ | Alcohol intake? / Fasting before test? / Diet high in carbs/sugar? |

### Symptom extraction from questionnaire answers (`nodes.py:_SYMPTOM_KEYWORDS`)
When a user answers "yes" to a question, the answer is matched against keyword → symptom mapping and passed to `rank_diseases()` as `reported_symptoms`. This activates `SYMPTOM_WEIGHT = 0.2` in ranking on re-analysis.

---

## §4 — Test Catalog

Costs are **illustrative INR estimates**. Turnaround strings must match the `turnaround_to_days()` parser in `ai/logic/burden.py`.

| Test | Cost (INR) | Turnaround | Confidence |
|---|---|---|---|
| CBC | 300 | Same day | sourced |
| Lipid Profile | 350 | Same day | sourced |
| HbA1c | 450 | Same day / next day | sourced |
| Thyroid Profile (T3/T4/TSH) | 550 | Next day | sourced |
| Liver Function Test | 400 | Same day | sourced |
| Kidney Function Test | 450 | Same day | estimate |
| Fasting Blood Sugar | 120 | Same day | estimate |
| Ferritin | 500 | Next day | estimate |
| Vitamin B12 | 800 | Next day | estimate |
| Iron Studies (Fe/TIBC) | 650 | Next day | estimate |

### Turnaround string → days mapping (`ai/logic/burden.py`)
| Turnaround string | Days |
|---|---|
| Contains "same" | 0 |
| Contains "next" | 1 |
| Contains "1-2" or "1 - 2" | 2 |
| Default / unrecognized | 1 |

---

## §5 — Burden Formula

Implemented in `ai/logic/burden.py`. **Pure Python — no LLM call.**

```
score = 0.5 × cost_norm + 0.3 × time_norm + 0.2 × test_norm
```

Where:
- `cost_norm  = clamp(total_cost_inr / 3000, 0, 1)` — COST_CAP = ₹3000
- `time_norm  = clamp(total_time_days / 5, 0, 1)` — TIME_CAP = 5 days
- `test_norm  = clamp(test_count / 6, 0, 1)` — TEST_COUNT_CAP = 6

Classification thresholds:
- **Low**: score < 0.33
- **Medium**: 0.33 ≤ score ≤ 0.66
- **High**: score > 0.66

Total time is the sum of `turnaround_to_days()` for each recommended test.

---

## §6 — Trend Analysis

Implemented in `ai/logic/trend.py` and `services/trends.py`. **Pure Python.**

Tracked analytes: Hemoglobin, HbA1c, TSH, Total cholesterol (via `TREND_ANALYTES` in `services/trends.py`).

Direction classification uses a **5% stable band** (`_STABLE_BAND = 0.05`):
- Consecutive values within ±5% of each other → `stable`
- Consistent rise across ≥2 points → `worsening` or `improving` (depends on analyte direction)
- Inconsistent → `fluctuating`

---

## Disclaimer

> This tool provides informational clinical decision support based on submitted reports and vitals. It is **not a medical diagnosis** and does not replace evaluation by a qualified clinician. Reference ranges, probabilities, and cost estimates are indicative and may differ from your lab and region. Consult a licensed healthcare professional before making any health decision.
