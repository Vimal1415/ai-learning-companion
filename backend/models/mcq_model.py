# backend/models/mcq_model.py

from sqlalchemy import Column, String, Integer, JSON
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class MCQDB(Base):
    __tablename__ = "mcqs"

    id = Column(String, primary_key=True, index=True)           # same as MCQ id
    question = Column(String, nullable=False)
    options = Column(ARRAY(String), nullable=False)             # list of 4 options
    correct = Column(String, nullable=False)                    # "A", "B", "C", "D"
    skill_tags = Column(ARRAY(String), default=[])              # list of skill tags
    difficulty = Column(String, default="medium")              # easy / medium / hard
    chunk_indices = Column(ARRAY(Integer), default=[])          # references to chunks in doc
    pdf_id = Column(String, nullable=True)                      # which PDF this belongs to
