import pandas as pd
from backend.database import get_transactions


def get_transaction_dataframe():
    rows = get_transactions()

    columns = [
        "ID",
        "Timestamp",
        "Amount",
        "Fraud Probability",
        "Risk Level",
        "Behavior Score",
        "Action"
    ]

    return pd.DataFrame(rows, columns=columns)


def get_analytics():
    df = get_transaction_dataframe()

    if df.empty:
        return {
            "total_transactions": 0,
            "total_amount": 0,
            "high_risk": 0,
            "medium_risk": 0,
            "low_risk": 0,
            "blocked": 0,
            "reviewed": 0,
            "approved": 0,
            "average_fraud_probability": 0,
            "data": df
        }

    return {
        "total_transactions": len(df),
        "total_amount": round(df["Amount"].sum(), 2),
        "high_risk": int((df["Risk Level"] == "HIGH").sum()),
        "medium_risk": int((df["Risk Level"] == "MEDIUM").sum()),
        "low_risk": int((df["Risk Level"] == "LOW").sum()),
        "blocked": int((df["Action"] == "BLOCK").sum()),
        "reviewed": int((df["Action"] == "REVIEW").sum()),
        "approved": int((df["Action"] == "APPROVE").sum()),
        "average_fraud_probability": round(
            df["Fraud Probability"].mean(), 4
        ),
        "data": df
    }