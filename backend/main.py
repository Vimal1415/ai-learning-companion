from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Query(BaseModel):
    question: str

@app.get("/")
def home():
    return {"status": "Backend running"}

@app.post("/ask")
def ask_question(payload: Query):
    return {"answer": f"You asked: {payload.question}"}

