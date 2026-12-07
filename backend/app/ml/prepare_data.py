
import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split


# --------------------------------------------------
# 1. DEFINE FILE PATH
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    BASE_DIR / "dataset" / "synthetic_career_responses.csv"
)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

dataset = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully.")

print("\nDataset shape:")
print(dataset.shape)


# --------------------------------------------------
# 3. SEPARATE FEATURES AND TARGET
# --------------------------------------------------

X = dataset.drop(columns=["preferred_domain"])

y = dataset["preferred_domain"]


print("\nFeatures shape:")
print(X.shape)

print("\nTarget shape:")
print(y.shape)


# --------------------------------------------------
# 4. SPLIT DATASET
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# --------------------------------------------------
# 5. DISPLAY SPLIT INFORMATION
# --------------------------------------------------

print("\nTraining data shape:")
print(X_train.shape)

print("\nTesting data shape:")
print(X_test.shape)

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())


# --------------------------------------------------
# 6. VERIFY SPLIT
# --------------------------------------------------

print("\n========== SPLIT VALIDATION ==========")

print("Total training records:", len(X_train))

print("Total testing records:", len(X_test))

print("Total records:", len(X_train) + len(X_test))

print("Training and testing overlap:",
      len(set(X_train.index) & set(X_test.index)))
