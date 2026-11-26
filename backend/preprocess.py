import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Load dataset
df = pd.read_csv("data/creditcard.csv.gz")

# Separate features and target
X = df.drop("Class", axis=1)
y = df["Class"]

# Scale Amount
scaler = StandardScaler()
X["Amount"] = scaler.fit_transform(X[["Amount"]])

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Preprocessing completed!")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Fraud cases in training:", y_train.sum())
print("Fraud cases in testing:", y_test.sum())