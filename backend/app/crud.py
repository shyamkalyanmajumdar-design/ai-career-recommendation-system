
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

from . import models, schemas, utils


# --------------------------------------------------
# 1. USER CRUD OPERATIONS
# --------------------------------------------------

def get_user_by_email(db: Session, email: str):
    """Find a user using their email address."""

    email = email.strip().lower()

    return db.query(models.User).filter(
        models.User.email == email
    ).first()


def get_user_by_id(db: Session, user_id: int):
    """Find a user using their ID."""

    return db.query(models.User).filter(
        models.User.id == user_id
    ).first()


def create_user(db: Session, user: schemas.UserCreate):
    """Hash password and create a new student account."""

    hashed_pw = utils.hash_password(user.password)

    db_user = models.User(
        email=user.email.strip().lower(),
        hashed_password=hashed_pw
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    except Exception:
        db.rollback()
        raise

    return db_user


# --------------------------------------------------
# 2. CAREER CRUD OPERATIONS
# --------------------------------------------------

def get_career(db: Session, career_id: int):
    """Fetch a single career by ID."""

    return db.query(models.Career).filter(
        models.Career.id == career_id
    ).first()


def get_careers(db: Session, skip: int = 0, limit: int = 100):
    """Fetch careers with pagination."""

    return db.query(models.Career).offset(skip).limit(limit).all()


def create_career(db: Session, career: schemas.CareerCreate):
    """Create and save a new career."""

    db_career = models.Career(
        title=career.title,
        description=career.description,
        qualifications=career.qualifications,
        required_skills=career.required_skills,
        salary_range=career.salary_range,
        education_level=career.education_level,
        outlook=career.outlook,
        possible_pathways=career.possible_pathways,
        category=career.category
    )

    try:
        db.add(db_career)
        db.commit()
        db.refresh(db_career)

    except IntegrityError:
        db.rollback()
        raise ValueError("Career title already exists")

    except Exception:
        db.rollback()
        raise

    return db_career


# --------------------------------------------------
# 3. ASSESSMENT QUESTION CRUD OPERATIONS
# --------------------------------------------------

def get_all_questions(db: Session):
    """
    Fetch only ML assessment questions.

    Questions are returned in Q01-Q36 order.
    Legacy questions with NULL question_code are excluded.
    """

    return (
        db.query(models.AssessmentQuestion)
        .filter(
            models.AssessmentQuestion.question_code.isnot(None)
        )
        .order_by(
            models.AssessmentQuestion.question_code
        )
        .all()
    )


def create_question(db: Session, question: schemas.QuestionCreate):
    """Create and save an assessment question."""

    db_question = models.AssessmentQuestion(
        question_code=question.question_code,
        question_text=question.question_text,
        category=question.category
    )

    try:
        db.add(db_question)
        db.commit()
        db.refresh(db_question)

    except Exception:
        db.rollback()
        raise

    return db_question


# --------------------------------------------------
# 4. ASSESSMENT ATTEMPT CRUD OPERATIONS
# --------------------------------------------------

def create_assessment_attempt(db: Session, user_id: int):
    """
    Return an existing in-progress attempt if available.
    Otherwise, create a new assessment attempt.
    """

    existing_attempt = (
        db.query(models.AssessmentAttempt)
        .filter(
            models.AssessmentAttempt.user_id == user_id,
            models.AssessmentAttempt.status == "in_progress"
        )
        .order_by(models.AssessmentAttempt.id.desc())
        .first()
    )

    if existing_attempt:
        return existing_attempt

    attempt = models.AssessmentAttempt(
        user_id=user_id,
        started_at=datetime.now(timezone.utc),
        status="in_progress"
    )

    try:
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

    except Exception:
        db.rollback()
        raise

    return attempt


def create_new_assessment_attempt(db: Session, user_id: int):
    """
    Explicitly create a fresh assessment attempt.

    Previous unfinished attempts are marked as abandoned.
    Completed attempts remain unchanged.
    """

    try:
        # Abandon previous unfinished attempts
        db.query(models.AssessmentAttempt).filter(
            models.AssessmentAttempt.user_id == user_id,
            models.AssessmentAttempt.status == "in_progress"
        ).update(
            {"status": "abandoned"},
            synchronize_session=False
        )

        # Create a fresh attempt
        attempt = models.AssessmentAttempt(
            user_id=user_id,
            started_at=datetime.now(timezone.utc),
            status="in_progress"
        )

        db.add(attempt)
        db.commit()
        db.refresh(attempt)

    except Exception:
        db.rollback()
        raise

    return attempt


def get_assessment_attempt(
    db: Session,
    attempt_id: int,
    user_id: int
):
    """
    Fetch an assessment attempt belonging to a particular student.
    """

    return db.query(models.AssessmentAttempt).filter(
        models.AssessmentAttempt.id == attempt_id,
        models.AssessmentAttempt.user_id == user_id
    ).first()


# --------------------------------------------------
# 5. ASSESSMENT RESPONSE CRUD OPERATIONS
# --------------------------------------------------

def create_user_response(
    db: Session,
    response: schemas.ResponseCreate,
    user_id: int
):
    """
    Save or update an answer within a particular assessment attempt.
    """

    # Verify attempt ownership
    attempt = get_assessment_attempt(
        db=db,
        attempt_id=response.attempt_id,
        user_id=user_id
    )

    if attempt is None:
        return None

    # Only allow responses for active attempts
    if attempt.status != "in_progress":
        return None

    # Verify that the question is an ML assessment question
    question = db.query(models.AssessmentQuestion).filter(
        models.AssessmentQuestion.id == response.question_id,
        models.AssessmentQuestion.question_code.isnot(None)
    ).first()

    if question is None:
        return None

    # Check for an existing response
    existing_response = db.query(
        models.AssessmentResponse
    ).filter(
        models.AssessmentResponse.attempt_id == response.attempt_id,
        models.AssessmentResponse.question_id == response.question_id
    ).first()

    try:
        if existing_response:
            # Update an existing answer
            existing_response.score = response.score
            db_response = existing_response

        else:
            # Create a new answer
            db_response = models.AssessmentResponse(
                user_id=user_id,
                question_id=response.question_id,
                attempt_id=response.attempt_id,
                score=response.score
            )

            db.add(db_response)

        db.commit()
        db.refresh(db_response)

    except Exception:
        db.rollback()
        raise

    return db_response


# --------------------------------------------------
# 6. COMPLETE ASSESSMENT ATTEMPT
# --------------------------------------------------

def complete_assessment_attempt(
    db: Session,
    attempt_id: int,
    user_id: int
):
    """
    Complete an assessment only when all 36 ML questions
    have been answered.
    """

    # Verify ownership
    attempt = get_assessment_attempt(
        db=db,
        attempt_id=attempt_id,
        user_id=user_id
    )

    if attempt is None:
        return None

    # Prevent completing an already completed or abandoned attempt
    if attempt.status != "in_progress":
        return None

    # Expected question codes
    expected_codes = {
        f"Q{i:02d}" for i in range(1, 37)
    }

    # Fetch responses for this attempt
    responses = db.query(
        models.AssessmentResponse
    ).filter(
        models.AssessmentResponse.attempt_id == attempt_id
    ).all()

    # Collect answered question codes
    answered_codes = {
        response.question.question_code
        for response in responses
        if response.question is not None
    }

    # Validate all 36 unique questions
    if len(responses) != 36 or answered_codes != expected_codes:
        return False

    # Mark assessment as completed
    attempt.status = "completed"
    attempt.completed_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(attempt)

    except Exception:
        db.rollback()
        raise

    return attempt
