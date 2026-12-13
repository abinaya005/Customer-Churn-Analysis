-- 1. What is the overall churn rate?
SELECT
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    COUNT(*) - SUM(Churn_Flag) AS retained_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers;

-- 2. Which contract type has the highest churn rate?
SELECT
    Contract,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- 3. How does churn change with tenure (0-12, 13-24, 25-48, 49-72 months)?
SELECT
    tenure_group,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY tenure_group
ORDER BY
    CASE tenure_group
        WHEN '0-12' THEN 1
        WHEN '13-24' THEN 2
        WHEN '25-48' THEN 3
        WHEN '49-72' THEN 4
        ELSE 5
    END;

-- 4. Do churned customers pay more per month than retained ones?
SELECT
    Churn,
    COUNT(*) AS customer_count,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
    ROUND(MIN(MonthlyCharges), 2) AS min_monthly_charges,
    ROUND(MAX(MonthlyCharges), 2) AS max_monthly_charges,
    ROUND(AVG(TotalCharges), 2) AS avg_total_charges
FROM customers
GROUP BY Churn
ORDER BY Churn DESC;

-- 5. Which payment method has the highest churn rate?
SELECT
    PaymentMethod,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;

-- 6. Does lack of TechSupport or OnlineSecurity increase churn?
SELECT
    'TechSupport' AS support_feature,
    TechSupport AS feature_status,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY TechSupport
UNION ALL
SELECT
    'OnlineSecurity' AS support_feature,
    OnlineSecurity AS feature_status,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY OnlineSecurity
ORDER BY support_feature, churn_rate_pct DESC;

-- 7. What is the churn rate for month-to-month + fiber optic + no tech support customers?
SELECT
    CASE
        WHEN Contract = 'Month-to-month'
             AND InternetService = 'Fiber optic'
             AND TechSupport = 'No'
        THEN 'Month-to-month + Fiber optic + No TechSupport'
        ELSE 'All Other Customers'
    END AS cohort,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(100.0 * SUM(Churn_Flag) / (SELECT SUM(Churn_Flag) FROM customers), 2) AS share_of_all_churn_pct
FROM customers
GROUP BY cohort
ORDER BY churn_rate_pct DESC;

-- 8. Which segments contribute the most churned customers?
SELECT
    Contract,
    InternetService,
    tenure_group,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / (SELECT SUM(Churn_Flag) FROM customers), 2) AS pct_of_total_churn,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS segment_churn_rate_pct
FROM customers
GROUP BY Contract, InternetService, tenure_group
HAVING SUM(Churn_Flag) > 0
ORDER BY churned_customers DESC
LIMIT 10;

-- 9. How much monthly revenue is lost to churn?
SELECT
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_revenue,
    ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS churned_monthly_revenue_lost,
    ROUND(SUM(CASE WHEN Churn_Flag = 0 THEN MonthlyCharges ELSE 0 END), 2) AS retained_monthly_revenue,
    ROUND(100.0 * SUM(CASE WHEN Churn_Flag = 1 THEN MonthlyCharges ELSE 0 END) / SUM(MonthlyCharges), 2) AS pct_monthly_revenue_lost,
    ROUND(AVG(CASE WHEN Churn_Flag = 1 THEN MonthlyCharges END), 2) AS avg_churned_monthly_charge
FROM customers;

-- 10. Which high-risk month-to-month cohort should retention target first?
SELECT
    InternetService,
    tenure_group,
    PaymentMethod,
    COUNT(*) AS total_customers,
    SUM(Churn_Flag) AS churned_customers,
    ROUND(100.0 * SUM(Churn_Flag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN Churn_Flag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_lost,
    ROUND(SUM(CASE WHEN Churn_Flag = 0 THEN MonthlyCharges ELSE 0 END), 2) AS active_monthly_revenue_at_risk
FROM customers
WHERE Contract = 'Month-to-month'
GROUP BY InternetService, tenure_group, PaymentMethod
HAVING COUNT(*) >= 30
ORDER BY churned_customers DESC, churn_rate_pct DESC
LIMIT 10;
