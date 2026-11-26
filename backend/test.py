from risk_engine import analyze_behavior, generate_alert


behavior = analyze_behavior(
    amount=15000,
    usual_amount=2000,
    transaction_hour=3,
    usual_hour=14,
    new_device=True,
    unusual_location=True,
    rapid_transactions=4
)

alert = generate_alert(
    fraud_probability=0.85,
    model_risk="HIGH",
    behavior_score=behavior["behavior_score"],
    behavior_risk=behavior["behavior_risk"]
)

print("\nBEHAVIOR ANALYSIS")
print("-----------------")
print("Behavior Score:", behavior["behavior_score"])
print("Behavior Risk:", behavior["behavior_risk"])
print("Flags:", behavior["flags"])

print("\nFRAUD ALERT")
print("-----------")
print("Combined Score:", alert["combined_score"])
print("Severity:", alert["severity"])
print("Action:", alert["action"])