-- 1. Top 10 customers requiring immediate attention

SELECT
    cp.customerID,
    ROUND(cp.churn_probability * 100, 2) AS churn_probability_percent,
    cp.risk_level,
    cp.risk_factors,
    cp.recommended_action
FROM customer_predictions cp
ORDER BY cp.churn_probability DESC
LIMIT 10;


-- 2. Count customers by risk level

SELECT
    risk_level,
    COUNT(*) AS customer_count
FROM customer_predictions
GROUP BY risk_level
ORDER BY
    FIELD(risk_level, 'HIGH', 'MEDIUM', 'LOW');


-- 3. Risk level by contract type

SELECT
    c.Contract,
    cp.risk_level,
    COUNT(*) AS customers
FROM customers c
JOIN customer_predictions cp
    ON c.customerID = cp.customerID
GROUP BY
    c.Contract,
    cp.risk_level
ORDER BY
    c.Contract,
    FIELD(cp.risk_level, 'HIGH', 'MEDIUM', 'LOW');


-- 4. HIGH-risk customers by payment method

SELECT
    c.PaymentMethod,
    COUNT(*) AS high_risk_customers
FROM customers c
JOIN customer_predictions cp
    ON c.customerID = cp.customerID
WHERE cp.risk_level = 'HIGH'
GROUP BY c.PaymentMethod
ORDER BY high_risk_customers DESC;