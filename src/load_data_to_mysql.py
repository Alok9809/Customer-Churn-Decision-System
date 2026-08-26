import pandas as pd
import mysql.connector

# -----------------------------
# 1. Load CSV
# -----------------------------
df = pd.read_csv("data/telco_churn.csv")

# Convert empty TotalCharges values to None
df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"],
    errors="coerce"
)

df = df.astype(object).where(pd.notnull(df), None)

print("CSV loaded successfully")
print("Rows:", len(df))


# -----------------------------
# 2. Connect to MySQL
# -----------------------------
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="MySQL@12345",
    database="churn_system"
)

cursor = connection.cursor()

print("Connected to MySQL")


# -----------------------------
# 3. Insert data
# -----------------------------
insert_query = """
INSERT INTO customers (
    customerID,
    gender,
    SeniorCitizen,
    Partner,
    Dependents,
    tenure,
    PhoneService,
    MultipleLines,
    InternetService,
    OnlineSecurity,
    OnlineBackup,
    DeviceProtection,
    TechSupport,
    StreamingTV,
    StreamingMovies,
    Contract,
    PaperlessBilling,
    PaymentMethod,
    MonthlyCharges,
    TotalCharges,
    Churn
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
)
"""

data = [
    tuple(row)
    for row in df.itertuples(index=False, name=None)
]

cursor.executemany(insert_query, data)

connection.commit()

print("Data inserted successfully")
print("Rows inserted:", cursor.rowcount)


# -----------------------------
# 4. Close connection
# -----------------------------
cursor.close()
connection.close()

print("MySQL connection closed")