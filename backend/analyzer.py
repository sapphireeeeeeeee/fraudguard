
from backend.predict import analyze_transaction
from backend.risk_engine import analyze_behavior, generate_alert
from backend.database import save_transaction


def analyze_full_transaction(
    transaction,
    usual_amount,
    usual_hour,
    transaction_hour,
    new_device=False,
    unusual_location=False,
    rapid_transactions=0,
    fraud_threshold=0.80,
    behavior_threshold=40
):
    has_ml_features = (
        all(f"V{i}" in transaction for i in range(1, 29))
        and "Time" in transaction
        and "Amount" in transaction
    )

    if has_ml_features:
        ml_result = analyze_transaction(transaction)
        fraud_probability = ml_result["fraud_probability"]
        model_risk = ml_result["risk_level"]
        top_factors = ml_result["top_factors"]
    else:
        fraud_probability = 0.0
        model_risk = "N/A"
        top_factors = []

    behavior_result = analyze_behavior(
        amount=transaction["Amount"],
        usual_amount=usual_amount,
        transaction_hour=transaction_hour,
        usual_hour=usual_hour,
        new_device=new_device,
        unusual_location=unusual_location,
        rapid_transactions=rapid_transactions,
        behavior_medium_threshold=40,
        behavior_high_threshold=70
    )

    score = behavior_result["behavior_score"]

    if fraud_probability >= fraud_threshold or score >= 70:
        final_risk = "HIGH"
        final_action = "BLOCK"
        final_severity = "CRITICAL"
    elif score >= 40 or fraud_probability >= 0.40:
        final_risk = "MEDIUM"
        final_action = "REVIEW"
        final_severity = "MEDIUM"
    else:
        final_risk = "LOW"
        final_action = "APPROVE"
        final_severity = "LOW"

    save_transaction(
        amount=transaction["Amount"],
        fraud_probability=fraud_probability,
        risk_level=final_risk,
        behavior_score=score,
        action=final_action
    )

    return {
        "fraud_probability": fraud_probability,
        "model_risk": model_risk,
        "top_factors": top_factors,
        "behavior_score": score,
        "behavior_risk": behavior_result["behavior_risk"],
        "behavior_flags": behavior_result["flags"],
        "combined_score": round(fraud_probability * 70 + score * 0.30, 2),
        "severity": final_severity,
        "action": final_action,
        "risk_level": final_risk,
        "analysis_mode": (
            "Historical ML + Behavioral Analysis"
            if has_ml_features
            else "New Transaction + Behavioral Analysis"
        )
    }
