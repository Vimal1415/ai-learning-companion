# backend/models/question.py

from pydantic import BaseModel
from typing import List

class MCQ(BaseModel):
    id: str
    question: str
    options: List[str]
    correct: str                       # "A", "B", "C", or "D"
    skill_tags: List[str] = []         # topic labels for weakness analysis
    difficulty: str = "medium"         # easy / medium / hard
    chunk_indices: List[int] = []      # traceability to document
