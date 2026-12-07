
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, crud, database, oauth2


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"]
)


# --------------------------------------------------
# 1. GET ALL ACTIVE ASSESSMENT QUESTIONS
# --------------------------------------------------

@router.get("/questions", response_model=List[schemas.QuestionResponse])
def get_questions(
    db: Session = Depends(database.get_db)
):
    questions = crud.get_all_questions(db)

    return questions


# --------------------------------------------------
# 2. CREATE AN ASSESSMENT QUESTION
# --------------------------------------------------

@router.post(
    "/questions",
    response_model=schemas.QuestionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_question(
    question: schemas.QuestionCreate,
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):
    new_question = crud.create_question(
        db=db,
        question=question
    )

    return new_question


# --------------------------------------------------
# 3. START OR CONTINUE AN EXISTING ASSESSMENT
# --------------------------------------------------

@router.post(
    "/start",
    response_model=schemas.AssessmentAttemptResponse,
    status_code=status.HTTP_201_CREATED
)
def start_assessment(
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):
    """
    Start an assessment.

    If the user already has an unfinished attempt,
    return that attempt instead of creating another one.
    """

    attempt = crud.create_assessment_attempt(
        db=db,
        user_id=current_user.id
    )

    return attempt


# --------------------------------------------------
# 4. START A COMPLETELY NEW ASSESSMENT (RETAKE)
# --------------------------------------------------

@router.post(
    "/retake",
    response_model=schemas.AssessmentAttemptResponse,
    status_code=status.HTTP_201_CREATED
)
def retake_assessment(
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):
    """
    Create a fresh assessment attempt.

    Any previous unfinished attempts are marked as abandoned.
    Completed attempts and their responses remain preserved.
    """

    attempt = crud.create_new_assessment_attempt(
        db=db,
        user_id=current_user.id
    )

    return attempt


# --------------------------------------------------
# 5. SUBMIT AN ANSWER
# --------------------------------------------------

@router.post(
    "/responses",
    response_model=schemas.ResponseResponse,
    status_code=status.HTTP_201_CREATED
)
def submit_response(
    response: schemas.ResponseCreate,
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):
    """
    Save or update an answer belonging to an assessment attempt.
    """

    new_response = crud.create_user_response(
        db=db,
        user_id=current_user.id,
        response=response
    )

    if new_response is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to save assessment response."
        )

    return new_response


# --------------------------------------------------
# 6. COMPLETE AN ASSESSMENT
# --------------------------------------------------

@router.post("/complete")
def complete_assessment(
    attempt_id: int,
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):
    """
    Mark an assessment attempt as completed.

    Completion is allowed only when all 36 questions
    have been answered.
    """

    result = crud.complete_assessment_attempt(
        db=db,
        user_id=current_user.id,
        attempt_id=attempt_id
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment attempt not found or already completed."
        )

    if result is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please answer all 36 questions before completing the assessment."
        )

    return {
        "message": "Assessment completed successfully.",
        "attempt_id": result.id,
        "status": result.status,
        "completed_at": result.completed_at
    }
