import pandas as pd
import random
import time

from backend.analyzer import analyze_full_transaction


DATA_PATH = "data/creditcard.csv.gz"


def load_transactions():
    return pd.read_csv(DATA_PATH)


def generate_transaction(df):
    # Pick a real transaction from the dataset
    row = df.sample(1).iloc[0]

    transaction = {
        "Time": row["Time"],
        "V1": row["V1"],
        "V2": row["V2"],
        "V3": row["V3"],
        "V4": row["V4"],
        "V5": row["V5"],
        "V6": row["V6"],
        "V7": row["V7"],
        "V8": row["V8"],
        "V9": row["V9"],
        "V10": row["V10"],
        "V11": row["V11"],
        "V12": row["V12"],
        "V13": row["V13"],
        "V14": row["V14"],
        "V15": row["V15"],
        "V16": row["V16"],
        "V17": row["V17"],
        "V18": row["V18"],
        "V19": row["V19"],
        "V20": row["V20"],
        "V21": row["V21"],
        "V22": row["V22"],
        "V23": row["V23"],
        "V24": row["V24"],
        "V25": row["V25"],
        "V26": row["V26"],
        "V27": row["V27"],
        "V28": row["V28"],
        "Amount": row["Amount"]
    }

    # Simulated behavioral information
    usual_amount = random.uniform(500, 5000)
    usual_hour = random.randint(7, 22)
    transaction_hour = random.randint(0, 23)

    new_device = random.random() < 0.15
    unusual_location = random.random() < 0.10
    rapid_transactions = random.randint(0, 5)

    return (
        transaction,
        usual_amount,
        usual_hour,
        transaction_hour,
        new_device,
        unusual_location,
        rapid_transactions
    )


def simulate_transaction():
    df = load_transactions()

    data = generate_transaction(df)

    result = analyze_full_transaction(
        transaction=data[0],
        usual_amount=data[1],
        usual_hour=data[2],
        transaction_hour=data[3],
        new_device=data[4],
        unusual_location=data[5],
        rapid_transactions=data[6]
    )

    return result


if __name__ == "__main__":
    print("FraudGuard AI Transaction Simulator")
    print("-----------------------------------")

    while True:
        result = simulate_transaction()

        print("\nNew Transaction")
        print("Fraud Probability:", result["fraud_probability"])
        print("Model Risk:", result["model_risk"])
        print("Behavior Risk:", result["behavior_risk"])
        print("Combined Score:", result["combined_score"])
        print("Severity:", result["severity"])
        print("Action:", result["action"])

        if result["behavior_flags"]:
            print("Behavior Flags:")
            for flag in result["behavior_flags"]:
                print("-", flag)

        time.sleep(3)