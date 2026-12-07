
import json
import numpy as np
import pandas as pd

from pathlib import Path


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

QUESTIONNAIRE_PATH = (
    BASE_DIR / "app" / "data" / "questionnaire.json"
)

OUTPUT_DIR = BASE_DIR / "dataset"

OUTPUT_FILE = OUTPUT_DIR / "synthetic_career_responses.csv"


# --------------------------------------------------
# 2. CONFIGURATION
# --------------------------------------------------

NUMBER_OF_STUDENTS = 1200

RANDOM_SEED = 42

rng = np.random.default_rng(RANDOM_SEED)


# --------------------------------------------------
# 3. LOAD QUESTIONNAIRE
# --------------------------------------------------

with open(QUESTIONNAIRE_PATH, "r", encoding="utf-8") as file:
    questionnaire = json.load(file)

questions = questionnaire["questions"]
categories = questionnaire["categories"]

print("Questionnaire loaded successfully.")


# --------------------------------------------------
# 4. GROUP QUESTIONS BY CATEGORY
# --------------------------------------------------

category_questions = {}

for category in categories:

    category_questions[category] = [
        question["id"]
        for question in questions
        if question["category"] == category
    ]


# --------------------------------------------------
# 5. GENERATE SYNTHETIC STUDENT RECORDS
# --------------------------------------------------

student_records = []

for student_number in range(NUMBER_OF_STUDENTS):

    # Assign a preferred career domain first.
    # Each domain has an equal chance of being selected.

    preferred_domain = rng.choice(categories)

    # Individual response tendency
    personal_baseline = rng.normal(3.0, 0.25)

    student_record = {}

    # Generate responses for each category

    for category in categories:

        # Give the preferred domain a higher
        # average interest score.

        if category == preferred_domain:
            category_mean = rng.normal(4.1, 0.35)

        else:
            category_mean = rng.normal(3.0, 0.45)

        # Add individual variation

        category_mean += personal_baseline - 3.0

        # Generate six question responses

        for question_id in category_questions[category]:

            response = rng.normal(category_mean, 0.8)

            # Likert scale must remain between 1 and 5

            response = int(np.clip(np.rint(response), 1, 5))

            student_record[question_id] = response

    # Store the target label

    student_record["preferred_domain"] = preferred_domain

    student_records.append(student_record)


# --------------------------------------------------
# 6. CONVERT RECORDS INTO A DATAFRAME
# --------------------------------------------------

dataset = pd.DataFrame(student_records)

# Keep columns in the correct order

feature_columns = [question["id"] for question in questions]

dataset = dataset[
    feature_columns + ["preferred_domain"]
]


# --------------------------------------------------
# 7. SAVE DATASET AS CSV
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

dataset.to_csv(OUTPUT_FILE, index=False)


# --------------------------------------------------
# 8. DISPLAY DATASET INFORMATION
# --------------------------------------------------

print("\nSynthetic dataset generated successfully!")

print("\nDataset shape:")
print(dataset.shape)

print("\nFirst five records:")
print(dataset.head())

print("\nPreferred domain distribution:")
print(dataset["preferred_domain"].value_counts())

print("\nMissing values:")
print(dataset.isnull().sum().sum())

print("\nDataset saved at:")
print(OUTPUT_FILE)


# --------------------------------------------------
# 9. DATASET VALIDATION
# --------------------------------------------------

print("\n========== DATASET VALIDATION ==========")

# Check total number of questions
print("Number of question columns:",
      len(feature_columns))

# Check number of student records
print("Number of student records:",
      len(dataset))

# Check minimum and maximum response values
print("Minimum response:",
      dataset[feature_columns].min().min())

print("Maximum response:",
      dataset[feature_columns].max().max())

# Check duplicate records
print("Duplicate records:",
      dataset.duplicated().sum())

# Check missing values
print("Missing values:",
      dataset.isnull().sum().sum())

# Check target categories
print("\nTarget categories:")
print(dataset["preferred_domain"].unique())
