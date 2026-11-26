
import pandas as pd
import numpy as np
import joblib
import shap

model = joblib.load("models/fraud_model.pkl")
scaler = joblib.load("models/scaler.pkl")

explainer = shap.TreeExplainer(model)

FEATURE_COLUMNS = [
    "Time",
    *[f"V{i}" for i in range(1, 29)],
    "Amount"
]


def analyze_transaction(transaction):
    df = pd.DataFrame([transaction])

    missing_features = [
        feature for feature in FEATURE_COLUMNS
        if feature not in df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing model features: {missing_features}"
        )

    df = df[FEATURE_COLUMNS].copy()

    df["Amount"] = scaler.transform(df[["Amount"]])

    fraud_probability = model.predict_proba(df)[0][1]

    if fraud_probability >= 0.80:
        risk_level = "HIGH"
    elif fraud_probability >= 0.40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    raw_values = explainer.shap_values(df)

    if isinstance(raw_values, list):
        values = np.asarray(raw_values[1])[0]
    else:
        values = np.asarray(raw_values)

        if values.ndim == 3:
            values = values[0, :, 1]
        else:
            values = values[0]

    shap_df = pd.DataFrame({
        "feature": FEATURE_COLUMNS,
        "impact": values
    })

    pattern_impact = shap_df[
        shap_df["feature"].str.match(r"V\d+")
    ]["impact"].sum()

    explanations = [
        {
            "feature": "Transaction Amount",
            "impact": float(
                shap_df.loc[
                    shap_df["feature"] == "Amount",
                    "impact"
                ].iloc[0]
            )
        },
        {
            "feature": "Transaction Timing",
            "impact": float(
                shap_df.loc[
                    shap_df["feature"] == "Time",
                    "impact"
                ].iloc[0]
            )
        },
        {
            "feature": "Overall Transaction Patterns",
            "impact": float(pattern_impact)
        }
    ]

    explanations.sort(
        key=lambda x: abs(x["impact"]),
        reverse=True
    )

    for item in explanations:
        item["direction"] = (
            "Increases fraud risk"
            if item["impact"] > 0
            else "Reduces fraud risk"
        )

        item["impact"] = round(item["impact"], 4)

    return {
        "fraud_probability": round(
            float(fraud_probability), 4
        ),
        "risk_level": risk_level,
        "top_factors": explanations
    }
