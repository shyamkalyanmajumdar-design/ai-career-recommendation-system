
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    BASE_DIR / "dataset" / "synthetic_career_responses.csv"
)

MODEL_DIR = Path(__file__).resolve().parent

MODEL_PATH = MODEL_DIR / "career_model.pkl"


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

dataset = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully.")

print("Dataset shape:", dataset.shape)


# --------------------------------------------------
# 3. SEPARATE FEATURES AND TARGET
# --------------------------------------------------

X = dataset.drop(columns=["preferred_domain"])

y = dataset["preferred_domain"]

print("\nFeatures:", X.shape)

print("Target:", y.shape)


# --------------------------------------------------
# 4. TRAIN-TEST SPLIT
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# --------------------------------------------------
# 5. CREATE RANDOM FOREST MODEL
# --------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    random_state=42,
    class_weight="balanced"
)


# --------------------------------------------------
# 6. TRAIN THE MODEL
# --------------------------------------------------

print("\nTraining Random Forest Classifier...")

model.fit(X_train, y_train)

print("Model training completed!")


# --------------------------------------------------
# 7. MAKE PREDICTIONS
# --------------------------------------------------

predictions = model.predict(X_test)


# --------------------------------------------------
# 8. EVALUATE MODEL
# --------------------------------------------------

accuracy = accuracy_score(y_test, predictions)

precision = precision_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)

recall = recall_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)

f1 = f1_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)


print("\n========== MODEL PERFORMANCE ==========")

print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1 Score:  {f1:.4f}")


# --------------------------------------------------
# 9. CLASSIFICATION REPORT
# --------------------------------------------------

print("\n========== CLASSIFICATION REPORT ==========")

print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)


# --------------------------------------------------
# 10. CONFUSION MATRIX
# --------------------------------------------------

print("\n========== CONFUSION MATRIX ==========")

print(
    confusion_matrix(
        y_test,
        predictions,
        labels=model.classes_
    )
)

print("\nClass order:")
print(model.classes_)


# --------------------------------------------------
# 11. SAVE TRAINED MODEL
# --------------------------------------------------

MODEL_DIR.mkdir(parents=True, exist_ok=True)

model_artifact = {
    "model": model,
    "feature_names": list(X.columns),
    "classes": list(model.classes_),
    "algorithm": "Random Forest Classifier"
}

joblib.dump(model_artifact, MODEL_PATH)

print("\nModel saved successfully!")

print("Model path:", MODEL_PATH)
