
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

# 1. Define paths
BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = BASE_DIR / "dataset" / "synthetic_career_responses.csv"

MODEL_DIR = Path(__file__).resolve().parent

MODEL_PATH = MODEL_DIR / "best_career_model.pkl"

# 2. Load dataset
dataset = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully.")

# 3. Separate features and target
X = dataset.drop(columns=["preferred_domain"])
y = dataset["preferred_domain"]

# 4. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Create Logistic Regression model
model = LogisticRegression(
    max_iter=2000,
    class_weight="balanced",
    random_state=42
)

# 6. Train model
print("\nTraining Logistic Regression...")

model.fit(X_train, y_train)

print("Training completed!")

# 7. Save model and related information
model_artifact = {
    "model": model,
    "feature_names": list(X.columns),
    "classes": list(model.classes_),
    "algorithm": "Logistic Regression"
}

joblib.dump(model_artifact, MODEL_PATH)

print("\nBest model saved successfully!")
print("Algorithm:", model_artifact["algorithm"])
print("Number of features:", len(model_artifact["feature_names"]))
print("Career domains:", model_artifact["classes"])
print("Saved location:", MODEL_PATH)
