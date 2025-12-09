# backend/services/attempt_service.py

from pydantic import BaseModel
from typing import List

class Attempt(BaseModel):
    user_id: str
    quiz_id: str
    mcq_id: str
    selected: str
    correct: bool
    skill_tags: List[str]
    difficulty: str

# In-memory DB (you can later replace with Postgres)
attempt_db: List[Attempt] = []


def save_attempt(attempt: Attempt):
    attempt_db.append(attempt)


def get_attempts_by_user(user_id: str):
    return [a for a in attempt_db if a.user_id == user_id]
