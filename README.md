# Customer Churn Analysis

An end-to-end portfolio data analytics project identifying the key drivers of customer churn in the IBM Telco Customer Churn dataset, validating findings across **Python (Pandas)**, **SQL (SQLite)**, and **Excel (openpyxl)**, and proposing a data-backed retention strategy for high-risk month-to-month cohorts.

---

## Dataset & Tools

- **Dataset**: IBM Telco Customer Churn (`data/Customer-Churn.csv`) — **7,043 rows**, **21 columns**, target column `Churn` (`Yes`/`No`).
- **Cleaning**:
  - Coerced `TotalCharges` from text to numeric; **11 blank values** (all with `tenure = 0`) were filled with `0.0`.
  - Mapped `SeniorCitizen` (`0`/`1` → `No`/`Yes`), created `Churn_Flag` (`1`/`0`), and bucketed `tenure` into `0-12`, `13-24`, `25-48`, and `49-72` months (`data/cleaned_customer_churn.csv`).
- **Tools**: Python (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`), SQL (`sqlite3`), Jupyter Notebook.

---

## Methodology

1. **Data Cleaning (Python/Pandas)**: Standardized types, handled `tenure = 0` blanks, engineered `Churn_Flag` and `tenure_group`.
2. **Exploratory Data Analysis ([notebooks/churn_eda.ipynb](notebooks/churn_eda.ipynb))**: Segmented churn by contract, tenure, monthly charges, services, payment method, and demographics, plus numeric correlations.
3. **SQL Cohort Analysis (`sql/churn.db`, `sql/churn_queries.sql`)**: Answered 10 business questions using SQLite queries executed via `sql/run_queries.py`.
4. **Excel Cross-Validation (`excel/churn_pivots.xlsx`)**: Built formatted summary sheets and a `Cross_Validation` tab verifying **72/72** checks match across Pandas, SQL, and Excel.

---

## Key Findings

Overall churn rate is **26.54%** (**1,869** churned vs. **5,174** retained out of **7,043** customers), representing **$139,130.85/month** in lost recurring revenue (**30.50%** of total **$456,116.60/month**).

### 1. Contract Type
| Contract | Customers | Churned | Churn Rate |
|---|---:|---:|---:|
| Month-to-month | 3,875 | 1,655 | **42.71%** |
| One year | 1,473 | 166 | 11.27% |
| Two year | 1,695 | 48 | 2.83% |

Month-to-month contracts account for **88.55%** of all churned customers (1,655 / 1,869).

![Churn by Contract](assets/01_churn_by_contract.png)

### 2. Tenure Group
| Tenure (Months) | Customers | Churned | Churn Rate |
|---|---:|---:|---:|
| 0-12 | 2,186 | 1,037 | **47.44%** |
| 13-24 | 1,024 | 294 | 28.71% |
| 25-48 | 1,594 | 325 | 20.39% |
| 49-72 | 2,239 | 213 | 9.51% |

Over half of all churn (**55.48%**, 1,037 customers) occurs within the first 12 months.

![Churn by Tenure Group](assets/02_churn_by_tenure_group.png)

### 3. Monthly Charges
Churned customers pay **$74.44/month** on average (median **$79.65**) compared to **$61.27/month** (median **$64.43**) for retained customers—a **+$13.17/month** premium. Customers paying **>$70/month** churn at **35.36%** (1,267 / 3,583).

![Monthly Charges Churned vs Retained](assets/03_monthly_charges_churned_vs_retained.png)

### 4. Internet Service
| Internet Service | Customers | Churned | Churn Rate |
|---|---:|---:|---:|
| Fiber optic | 3,096 | 1,297 | **41.89%** |
| DSL | 2,421 | 459 | 18.96% |
| No | 1,526 | 113 | 7.40% |

Fiber optic customers churn at more than double the rate of DSL customers (**41.89%** vs. **18.96%**).

![Churn by Internet Service](assets/04_churn_by_internet_service.png)

### 5. Payment Method
| Payment Method | Customers | Churned | Churn Rate |
|---|---:|---:|---:|
| Electronic check | 2,365 | 1,071 | **45.29%** |
| Mailed check | 1,612 | 308 | 19.11% |
| Bank transfer (automatic) | 1,544 | 258 | 16.71% |
| Credit card (automatic) | 1,522 | 232 | 15.24% |

Electronic check users churn at **45.29%**, nearly 3x the rate of automatic credit card payers (**15.24%**).

![Churn by Payment Method](assets/05_churn_by_payment_method.png)

### 6. TechSupport & OnlineSecurity
Customers without `TechSupport` churn at **41.64%** (vs. **15.17%** with it), and customers without `OnlineSecurity` churn at **41.77%** (vs. **14.61%** with it).

![Churn by TechSupport and OnlineSecurity](assets/06_churn_by_techsupport_onlinesecurity.png)

### 7. Demographics
`SeniorCitizen = Yes` (**41.68%** vs. **23.61%**), `Partner = No` (**32.96%** vs. **19.66%**), and `Dependents = No` (**31.28%** vs. **15.45%**) show elevated churn, while `gender` is nearly identical (**26.92%** Female vs. **26.16%** Male).

![Churn by Demographics](assets/07_churn_by_demographics.png)

### 8. Numeric Correlations with Churn
`tenure` has the strongest negative correlation with `Churn_Flag` (**-0.35**), followed by `TotalCharges` (**-0.20**), while `MonthlyCharges` is positively correlated (**+0.19**).

![Correlation Heatmap](assets/08_correlation_heatmap.png)

---

## SQL Business Questions (`sql/churn_queries.sql`)

1. **What is the overall churn rate?** — **26.54%** (1,869 churned / 7,043 total).
2. **Which contract type has the highest churn rate?** — `Month-to-month` at **42.71%** (1,655 / 3,875).
3. **How does churn change with tenure?** — Drops steadily from **47.44%** (`0-12` mo) to **28.71%** (`13-24` mo), **20.39%** (`25-48` mo), and **9.51%** (`49-72` mo).
4. **Do churned customers pay more per month than retained ones?** — Yes: **$74.44/mo** vs. **$61.27/mo** (+$13.17/mo).
5. **Which payment method has the highest churn rate?** — `Electronic check` at **45.29%** (1,071 / 2,365).
6. **Does lack of TechSupport or OnlineSecurity increase churn?** — Yes: lacking either nearly triples churn (**41.64%** / **41.77%** vs. **15.17%** / **14.61%**).
7. **What is the churn rate for month-to-month + fiber optic + no tech support customers?** — **57.52%** (1,033 / 1,796), representing **55.27%** of all churned customers.
8. **Which segments contribute the most churned customers?** — `Month-to-month | Fiber optic | 0-12` leads with **643** churned (**34.40%** of all churn; **70.20%** segment churn rate).
9. **How much monthly revenue is lost to churn?** — **$139,130.85/month** (**30.50%** of total monthly revenue).
10. **Which high-risk month-to-month cohort should retention target first?** — `Month-to-month + Fiber optic + 0-12 months + Electronic check` (**71.16%** churn rate, **$37,166.00/mo** lost, **$14,768.95/mo** active revenue at risk).

---

## Churn-Mitigation Strategy (Month-to-Month Focus)

1. **Target the #1 High-Risk Cohort First**: Prioritize `Month-to-month + Fiber optic + 0-12 months + Electronic check` (**71.16%** churn, **$14,768.95/mo** active revenue at risk) with proactive 30/60/90-day onboarding check-ins.
2. **Incentivize 1-Year / 2-Year Contract Upgrades**: Offer a 10–15% bill credit for `Month-to-month` (**42.71%** churn) customers who switch to `One year` (**11.27%** churn) or `Two year` (**2.83%** churn) plans.
3. **Bundle TechSupport & OnlineSecurity**: Include 3–6 months of free `TechSupport` and `OnlineSecurity` for `Fiber optic` (**41.89%** churn) subscribers, addressing the **57.52%** churn rate in `Month-to-month + Fiber optic + No TechSupport`.
4. **Nudge Electronic Check Users to Autopay**: Offer a $5/month autopay discount to move `Electronic check` (**45.29%** churn) customers to `Credit card (automatic)` (**15.24%**) or `Bank transfer (automatic)` (**16.71%**).

---

## Project Structure & How to Run

```text
.
├── assets/                  # 8 exported PNG charts for README
├── data/
│   ├── Customer-Churn.csv
│   └── cleaned_customer_churn.csv
├── excel/
│   └── churn_pivots.xlsx    # Formatted summaries + Pandas/SQL/Excel Cross_Validation
├── notebooks/
│   ├── churn_eda.ipynb      # Full EDA notebook (tables + inline charts)
│   └── export_charts.py     # Reproducible chart exporter
├── sql/
│   ├── churn.db             # SQLite database (table: customers)
│   ├── churn_queries.sql    # 10 commented business-question queries
│   └── run_queries.py       # Python runner for all SQL queries
├── requirements.txt
├── .gitignore
└── README.md
```

### Run Locally
```bash
python -m pip install -r requirements.txt
python sql/run_queries.py
python notebooks/export_charts.py
```

For the full interactive analysis, open [notebooks/churn_eda.ipynb](notebooks/churn_eda.ipynb).
