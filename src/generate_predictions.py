import pandas as pd
import mysql.connector
import joblib
import os


# ============================================================
# 1. DATABASE CONNECTION
# ============================================================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="MySQL@12345",
    database="churn_system"
)

print("Connected to MySQL")


# ============================================================
# 2. LOAD CUSTOMER DATA FROM MYSQL
# ============================================================

query = "SELECT * FROM customers"

df = pd.read_sql(query, db)

print("Customers loaded from MySQL:", len(df))


# ============================================================
# 3. KEEP CUSTOMER IDs
# ============================================================

customer_ids = df["customerID"].copy()


# ============================================================
# 4. PREPARE FEATURES
# ============================================================

# ============================================================
# 4. PREPARE FEATURES
# ============================================================

X = df.drop(columns=["customerID", "Churn"])

# Handle missing TotalCharges values
X["TotalCharges"] = pd.to_numeric(
    X["TotalCharges"],
    errors="coerce"
)

X["TotalCharges"] = X["TotalCharges"].fillna(0)


# ============================================================
# 5. LOAD SAVED PREPROCESSOR AND MODEL
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

preprocessor = joblib.load(
    os.path.join(BASE_DIR, "models", "preprocessor.pkl")
)

model = joblib.load(
    os.path.join(BASE_DIR, "models", "logistic_regression.pkl")
)

print("Model and preprocessor loaded")


# ============================================================
# 6. TRANSFORM DATA
# ============================================================

X_processed = preprocessor.transform(X)

print("Processed shape:", X_processed.shape)


# ============================================================
# 7. PREDICT CHURN PROBABILITY
# ============================================================

churn_probability = model.predict_proba(X_processed)[:, 1]


# ============================================================
# 8. APPLY BUSINESS THRESHOLD
# ============================================================

threshold = 0.40

predictions = (churn_probability >= threshold).astype(int)


# ============================================================
# 9. CREATE RISK LEVEL
# ============================================================

def get_risk_level(probability):

    if probability >= 0.70:
        return "HIGH"

    elif probability >= 0.40:
        return "MEDIUM"

    else:
        return "LOW"


risk_levels = [
    get_risk_level(prob)
    for prob in churn_probability
]


# ============================================================
# 10. CREATE RISK FACTORS
# ============================================================

def get_risk_factors(row):

    factors = []

    if row["Contract"] == "Month-to-month":
        factors.append("Month-to-month contract")

    if row["tenure"] <= 12:
        factors.append("Low tenure")

    if row["MonthlyCharges"] >= 80:
        factors.append("High monthly charges")

    if row["PaymentMethod"] == "Electronic check":
        factors.append("Electronic check payment")

    if row["InternetService"] == "Fiber optic":
        factors.append("Fiber optic service")

    if not factors:
        factors.append("No major risk factor identified")

    return ", ".join(factors)


risk_factors = [
    get_risk_factors(row)
    for _, row in df.iterrows()
]


# ============================================================
# 11. RECOMMENDED ACTION
# ============================================================

def get_action(risk_level, factors):

    if risk_level == "HIGH":

        if "Low tenure" in factors:
            return "Early-tenure retention offer"

        elif "High monthly charges" in factors:
            return "Review pricing and offer"

        else:
            return "Immediate retention outreach"

    elif risk_level == "MEDIUM":

        return "Targeted retention campaign"

    else:

        return "Standard customer engagement"


recommended_actions = [
    get_action(risk, factors)
    for risk, factors in zip(
        risk_levels,
        risk_factors
    )
]


# ============================================================
# 12. CREATE PREDICTION DATAFRAME
# ============================================================

prediction_df = pd.DataFrame({

    "customerID": customer_ids,

    "churn_probability": churn_probability,

    "risk_level": risk_levels,

    "risk_factors": risk_factors,

    "recommended_action": recommended_actions

})


print("\nPrediction summary:")

print(
    prediction_df["risk_level"].value_counts()
)


# ============================================================
# 13. INSERT PREDICTIONS INTO MYSQL
# ============================================================

cursor = db.cursor()


# Remove previous predictions
cursor.execute(
    "TRUNCATE TABLE customer_predictions"
)


insert_query = """
INSERT INTO customer_predictions
(
    customerID,
    churn_probability,
    risk_level,
    risk_factors,
    recommended_action
)
VALUES (%s, %s, %s, %s, %s)
"""


data = [

    (
        row["customerID"],
        float(row["churn_probability"]),
        row["risk_level"],
        row["risk_factors"],
        row["recommended_action"]
    )

    for _, row in prediction_df.iterrows()

]


cursor.executemany(
    insert_query,
    data
)


db.commit()


print("\nPredictions inserted successfully")
print("Rows inserted:", cursor.rowcount)


# ============================================================
# 14. CLOSE DATABASE
# ============================================================

cursor.close()
db.close()

print("MySQL connection closed")