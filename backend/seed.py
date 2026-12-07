
import json
from pathlib import Path

from app.database import SessionLocal, engine, Base
from app.models import Career, AssessmentQuestion


# --------------------------------------------------
# 1. STARTER CAREERS
# --------------------------------------------------

CAREERS = [
    {
        "title": "Data Analyst",
        "description": "Finds trends in large datasets.",
        "category": "Analytical"
    },
    {
        "title": "Software Engineer",
        "description": "Builds applications and systems.",
        "category": "Analytical"
    },
    {
        "title": "Social Worker",
        "description": "Helps individuals cope with life's challenges.",
        "category": "Empathetic"
    },
    {
        "title": "Nurse",
        "description": "Provides medical care and emotional support.",
        "category": "Empathetic"
    },
    {
        "title": "Graphic Designer",
        "description": "Creates visual concepts to communicate ideas.",
        "category": "Creative"
    },
    {
        "title": "UX/UI Designer",
        "description": "Designs intuitive digital user experiences.",
        "category": "Creative"
    }
]


# --------------------------------------------------
# 2. LOAD QUESTIONNAIRE
# --------------------------------------------------

def load_questionnaire():
    """Load and validate the 36-question questionnaire."""

    project_dir = Path(__file__).resolve().parent

    questionnaire_path = (
        project_dir / "app" / "data" / "questionnaire.json"
    )

    with open(questionnaire_path, "r", encoding="utf-8") as file:
        questionnaire = json.load(file)

    questions = questionnaire["questions"]

    # Validate question count
    if len(questions) != 36:
        raise ValueError(
            f"Expected 36 questions, found {len(questions)}"
        )

    # Validate question codes
    question_codes = [q["id"] for q in questions]

    expected_codes = [
        f"Q{i:02d}" for i in range(1, 37)
    ]

    if question_codes != expected_codes:
        raise ValueError(
            "Question codes must be ordered from Q01 to Q36."
        )

    # Validate that every category has exactly six questions
    categories = {}

    for question in questions:

        category = question["category"]

        categories[category] = categories.get(category, 0) + 1

    if len(categories) != 6 or any(
        count != 6 for count in categories.values()
    ):
        raise ValueError(
            "Each of the six categories must contain six questions."
        )

    return questions


# --------------------------------------------------
# 3. SEED DATABASE
# --------------------------------------------------

def seed_database():

    print("Building database tables...")

    # Creates missing tables, but does not modify existing columns
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:

        # ------------------------------------------
        # ADD MISSING CAREERS
        # ------------------------------------------

        print("\nChecking starter careers...")

        for career_data in CAREERS:

            existing_career = db.query(Career).filter(
                Career.title == career_data["title"]
            ).first()

            if existing_career is None:

                db.add(Career(**career_data))

                print(
                    f"Added career: {career_data['title']}"
                )

        db.flush()

        # ------------------------------------------
        # LOAD QUESTIONNAIRE
        # ------------------------------------------

        print("\nLoading questionnaire...")

        questions = load_questionnaire()

        added_count = 0
        updated_count = 0
        unchanged_count = 0

        # ------------------------------------------
        # INSERT OR UPDATE QUESTIONS
        # ------------------------------------------

        for question_data in questions:

            question_code = question_data["id"]

            existing_question = db.query(
                AssessmentQuestion
            ).filter(
                AssessmentQuestion.question_code == question_code
            ).first()

            if existing_question is None:

                new_question = AssessmentQuestion(
                    question_code=question_code,
                    question_text=question_data["question_text"],
                    category=question_data["category"]
                )

                db.add(new_question)

                added_count += 1

                print(f"Added: {question_code}")

            else:

                # Update text/category without changing question ID
                if (
                    existing_question.question_text
                    != question_data["question_text"]
                    or existing_question.category
                    != question_data["category"]
                ):

                    existing_question.question_text = (
                        question_data["question_text"]
                    )

                    existing_question.category = (
                        question_data["category"]
                    )

                    updated_count += 1

                    print(f"Updated: {question_code}")

                else:

                    unchanged_count += 1

        # ------------------------------------------
        # COMMIT DATABASE CHANGES
        # ------------------------------------------

        db.commit()

        # ------------------------------------------
        # DISPLAY SUMMARY
        # ------------------------------------------

        active_count = db.query(
            AssessmentQuestion
        ).filter(
            AssessmentQuestion.question_code.isnot(None)
        ).count()

        legacy_count = db.query(
            AssessmentQuestion
        ).filter(
            AssessmentQuestion.question_code.is_(None)
        ).count()

        print("\n========== SEED SUMMARY ==========")

        print(f"New questions added: {added_count}")
        print(f"Questions updated: {updated_count}")
        print(f"Questions unchanged: {unchanged_count}")

        print(f"Active ML questions: {active_count}")
        print(f"Legacy questions preserved: {legacy_count}")

        print("\nDatabase seeding completed successfully!")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# --------------------------------------------------
# 4. RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    seed_database()
