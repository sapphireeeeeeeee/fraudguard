import pandas as pd

df = pd.read_csv("data/creditcard.csv.gz")

print("Dataset shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())

print("\nFraud distribution:")
print(df["Class"].value_counts())

print("\nMissing values:")
print(df.isnull().sum().sum())