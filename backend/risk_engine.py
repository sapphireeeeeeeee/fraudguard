def analyze_behavior(
    amount,
    usual_amount,
    transaction_hour,
    usual_hour,
    new_device=False,
    unusual_location=False,
    rapid_transactions=0,
    behavior_medium_threshold=40,
    behavior_high_threshold=70
):
    behavior_flags = []
    behavior_score = 0

    if usual_amount > 0 and amount >= usual_amount * 3:
        behavior_flags.append(
            "Transaction amount is unusually high"
        )
        behavior_score += 25

    if abs(transaction_hour - usual_hour) >= 5:
        behavior_flags.append(
            "Transaction occurred at an unusual time"
        )
        behavior_score += 15

    if new_device:
        behavior_flags.append(
            "New or unrecognized device"
        )
        behavior_score += 20

    if unusual_location:
        behavior_flags.append(
            "Unusual transaction location"
        )
        behavior_score += 20

    if rapid_transactions >= 3:
        behavior_flags.append(
            "Multiple transactions in a short period"
        )
        behavior_score += 20

    behavior_score = min(behavior_score, 100)

    if behavior_score >= behavior_high_threshold:
        behavior_risk = "HIGH"
    elif behavior_score >= behavior_medium_threshold:
        behavior_risk = "MEDIUM"
    else:
        behavior_risk = "LOW"

    return {
        "behavior_score": behavior_score,
        "behavior_risk": behavior_risk,
        "flags": behavior_flags
    }

def generate_alert(
    fraud_probability,
    model_risk,
    behavior_score,
    behavior_risk,
    fraud_threshold=0.80,
    behavior_threshold=40,
    behavior_high_threshold=70
):
    combined_score = (
        fraud_probability * 70
        + behavior_score * 0.30
    )

    # Final risk level: three distinct levels
    if (
        fraud_probability >= fraud_threshold
        or behavior_score >= behavior_high_threshold
        or combined_score >= 80
    ):
        final_risk = "HIGH"

    elif (
        behavior_score >= behavior_threshold
        or combined_score >= 40
        or fraud_probability >= 0.40
    ):
        final_risk = "MEDIUM"

    else:
        final_risk = "LOW"

    # Action is decided separately from risk level
    if final_risk == "HIGH":
        action = "BLOCK"
        severity = "CRITICAL"

    elif final_risk == "MEDIUM":
        action = "REVIEW"
        severity = "MEDIUM"

    else:
        action = "APPROVE"
        severity = "LOW"

    return {
        "combined_score": round(combined_score, 2),
        "severity": severity,
        "action": action,
        "final_risk": final_risk,
        "model_risk": model_risk,
        "behavior_risk": behavior_risk
    }
