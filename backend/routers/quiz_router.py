from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from backend.services.quiz_service import QuizService
from backend.services.attempt_service import Attempt, save_attempt

router = APIRouter()

# -------------------------------
# REQUEST MODELS
# -------------------------------
class GenerateRequest(BaseModel):
    source: Optional[str] = "full"         # "full", "introduction", etc.
    num_questions: Optional[int] = 5       # default 5 MCQs


class SubmitRequest(BaseModel):
    user_id: str
    quiz_id: str
    answers: dict   # { mcq_id: "B" }


# -------------------------------
# GENERATE QUIZ
# -------------------------------
@router.post("/generate")
def generate_quiz(payload: GenerateRequest):
    """
    Generate quiz from specified source and number of questions
    """
    try:
        response = QuizService.generate_quiz(
            source=payload.source,
            num_questions=payload.num_questions or 5
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------
# SUBMIT QUIZ
# -------------------------------
@router.post("/submit")
def submit_quiz(payload: SubmitRequest):
    result = QuizService.submit_quiz(
        quiz_id=payload.quiz_id,
        user_answers=payload.answers
    )

    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])

    # Save attempts
    for q in result["questions"]:
        attempt = Attempt(
            user_id=payload.user_id,
            quiz_id=payload.quiz_id,
            mcq_id=q["id"],
            selected=q["user"],
            correct=(q["user"] == q["correct"]),
            skill_tags=q.get("skill_tags", []),
            difficulty=q.get("difficulty", "medium")
        )
        save_attempt(attempt)

    return result

