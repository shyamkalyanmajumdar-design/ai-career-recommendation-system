
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, database, oauth2
from ..ml.predict import predict_career, feature_names


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


# --------------------------------------------------
# 1. GET CAREER RECOMMENDATIONS USING LATEST ATTEMPT
# --------------------------------------------------

@router.get("/")
def get_career_recommendations(
    db: Session = Depends(database.get_db),
    current_user=Depends(oauth2.get_current_user)
):

    # 1. Find the latest completed assessment attempt
    latest_attempt = (
        db.query(models.AssessmentAttempt)
        .filter(
            models.AssessmentAttempt.user_id == current_user.id,
            models.AssessmentAttempt.status == "completed"
        )
        .order_by(
            models.AssessmentAttempt.completed_at.desc(),
            models.AssessmentAttempt.id.desc()
        )
        .first()
    )

    # 2. Check whether a completed attempt exists
    if latest_attempt is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complete the career assessment first."
        )

    # 3. Retrieve responses belonging ONLY to this attempt
    user_responses = (
        db.query(
            models.AssessmentResponse,
            models.AssessmentQuestion
        )
        .join(
            models.AssessmentQuestion,
            models.AssessmentResponse.question_id
            == models.AssessmentQuestion.id
        )
        .filter(
            models.AssessmentResponse.user_id == current_user.id,
            models.AssessmentResponse.attempt_id == latest_attempt.id,
            models.AssessmentQuestion.question_code.isnot(None)
        )
        .order_by(models.AssessmentResponse.id.asc())
        .all()
    )

    # 4. Keep the latest response for each question code
    latest_responses = {}

    for response, question in user_responses:
        latest_responses[question.question_code] = response.score

    # 5. Check whether all 36 model questions were answered
    missing_questions = [
        code for code in feature_names
        if code not in latest_responses
    ]

    if missing_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "The completed assessment is missing responses.",
                "missing_questions": missing_questions
            }
        )

    # 6. Arrange answers in the exact order expected by the ML model
    ordered_responses = [
        latest_responses[code]
        for code in feature_names
    ]

    # 7. Generate the ML prediction
    try:
        prediction_result = predict_career(ordered_responses)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    predicted_domain = str(
        prediction_result["predicted_domain"]
    )

    probabilities = prediction_result["probabilities"]

    # 8. Find careers matching the predicted domain
    recommended_careers = (
        db.query(models.Career)
        .filter(
            models.Career.category == predicted_domain
        )
        .all()
    )

    # 9. Check whether matching careers exist
    if not recommended_careers:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"No careers found for the predicted domain: "
                f"{predicted_domain}"
            )
        )

    # 10. Return the prediction and career recommendations
    return {
        "attempt_id": latest_attempt.id,
        "predicted_domain": predicted_domain,
        "probabilities": probabilities,
        "recommended_careers": recommended_careers,
        "model_note": (
            "This prototype model was trained using synthetic data. "
            "Its predictions are indicative and require validation "
            "with real student data."
        )
    }
