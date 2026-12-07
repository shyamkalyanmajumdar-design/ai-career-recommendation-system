
import joblib
import pandas as pd

from pathlib import Path

# 1. Locate the saved model
MODEL_DIR = Path(__file__).resolve().parent

MODEL_PATH = MODEL_DIR / "best_career_model.pkl"

# 2. Load the trained model
model_artifact = joblib.load(MODEL_PATH)

model = model_artifact["model"]

feature_names = model_artifact["feature_names"]

classes = model_artifact["classes"]

print("Career prediction model loaded successfully!")


# 3. Create prediction function
def predict_career(responses):

    # Check the number of responses
    if len(responses) != len(feature_names):
        raise ValueError(
            f"Expected {len(feature_names)} responses, "
            f"but received {len(responses)}."
        )

    # Validate response values
    if any(
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not 1 <= value <= 5
        for value in responses
    ):
        raise ValueError(
            "All responses must be numbers between 1 and 5."
        )

    # Convert responses into a DataFrame
    input_data = pd.DataFrame(
        [responses],
        columns=feature_names
    )

    # Predict the career domain
    prediction = model.predict(input_data)[0]

    # Calculate probability for each domain
    probabilities = model.predict_proba(input_data)[0]

    # Organize probability results
    probability_results = {
        classes[index]: round(float(probabilities[index]) * 100, 2)
        for index in range(len(classes))
    }

    # Return prediction and probabilities
    return {
        "predicted_domain": prediction,
        "probabilities": probability_results
    }


# 4. Test the prediction function
if __name__ == "__main__":

    sample_responses = [
        5, 4, 5, 5, 4, 5,  # Analytical
        2, 3, 2, 3, 2, 3,  # Creative
        3, 2, 3, 2, 3, 2,  # Leadership
        3, 2, 3, 2, 3, 2,  # Communication
        2, 3, 2, 3, 2, 3,  # Empathetic
        2, 3, 2, 3, 2, 3   # Entrepreneurial
    ]

    result = predict_career(sample_responses)

    print("\n========== CAREER PREDICTION ==========")

    print("Predicted Domain:", result["predicted_domain"])

    print("\nDomain Probabilities:")

    for domain, probability in result["probabilities"].items():
        print(f"{domain}: {probability}%")
