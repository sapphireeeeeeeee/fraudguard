from backend.analytics import get_transaction_dataframe


def get_fraud_alerts():
    df = get_transaction_dataframe()

    if df.empty:
        return df

    alerts = df[
        df["Action"].isin(["BLOCK", "REVIEW"])
    ].copy()

    return alerts


def get_high_risk_transactions():
    df = get_transaction_dataframe()

    if df.empty:
        return df

    return df[
        (df["Risk Level"] == "HIGH") |
        (df["Action"] == "BLOCK")
    ].copy()


def get_alert_summary():
    df = get_transaction_dataframe()

    if df.empty:
        return {
            "total_alerts": 0,
            "critical": 0,
            "high": 0,
            "medium": 0
        }

    critical = int((df["Action"] == "BLOCK").sum())
    high = int((df["Action"] == "REVIEW").sum())

    medium = int(
        (
            (df["Risk Level"] == "MEDIUM") &
            (df["Action"] == "MONITOR")
        ).sum()
    )

    return {
        "total_alerts": critical + high + medium,
        "critical": critical,
        "high": high,
        "medium": medium
    }