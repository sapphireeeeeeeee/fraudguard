from backend.analytics import get_transaction_dataframe


def get_risk_monitor():
    df = get_transaction_dataframe()

    if df.empty:
        return {
            "current_risk": "LOW",
            "risk_score": 0,
            "high_risk_count": 0,
            "recent_high_risk": []
        }

    high_risk_count = int(
        (df["Risk Level"] == "HIGH").sum()
    )

    average_probability = df["Fraud Probability"].mean()

    risk_score = round(average_probability * 100, 2)

    if risk_score >= 80:
        current_risk = "CRITICAL"
    elif risk_score >= 60:
        current_risk = "HIGH"
    elif risk_score >= 40:
        current_risk = "MEDIUM"
    else:
        current_risk = "LOW"

    recent_high_risk = df[
        (df["Risk Level"] == "HIGH") |
        (df["Action"] == "BLOCK")
    ].head(10)

    return {
        "current_risk": current_risk,
        "risk_score": risk_score,
        "high_risk_count": high_risk_count,
        "recent_high_risk": recent_high_risk
    }