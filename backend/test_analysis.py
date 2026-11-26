from predict import analyze_transaction

transaction = {
    "Time": 50000,
    "V1": -1.2,
    "V2": 0.5,
    "V3": 1.1,
    "V4": 0.2,
    "V5": -0.4,
    "V6": 0.3,
    "V7": -0.2,
    "V8": 0.1,
    "V9": -0.5,
    "V10": 0.2,
    "V11": -0.1,
    "V12": 0.3,
    "V13": 0.1,
    "V14": -0.2,
    "V15": 0.4,
    "V16": -0.1,
    "V17": 0.2,
    "V18": -0.3,
    "V19": 0.1,
    "V20": 0.2,
    "V21": -0.1,
    "V22": 0.3,
    "V23": 0.1,
    "V24": -0.2,
    "V25": 0.2,
    "V26": -0.1,
    "V27": 0.1,
    "V28": 0.2,
    "Amount": 250
}

result = analyze_transaction(transaction)

print("\nFraud Probability:", result["fraud_probability"])
print("Risk Level:", result["risk_level"])

print("\nTop Risk Factors:")
for factor in result["top_factors"]:
    print(f"{factor['feature']}: {factor['impact']:.4f}")