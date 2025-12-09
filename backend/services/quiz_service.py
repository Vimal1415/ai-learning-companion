import uuid
from groq import Groq
import os

from backend.models.question import MCQ
from backend.services.ingest import vector_metadata
from backend.services.quiz_service_utils import parse_mcq_text
from backend.services.skill_tag_service import generate_skill_tags

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class QuizService:
    """
    Stores active quizzes in memory.
    Structure:
    {
        quiz_id: {
            "pdf_id": ...,
            "questions": [...MCQ objects...]
        }
    }
    """
    active_quizzes = {}

    # ----------------------------------------------------------
    #                 QUIZ GENERATION
    # ----------------------------------------------------------
    @staticmethod
    def generate_quiz(source: str | None = "full", num_questions: int = 5):
        pdf_id = "default_pdf_id"

        # -----------------------------
        # Select relevant chunks
        # -----------------------------
        if source and source.lower() != "full":
            selected_chunks = [
                meta["text"] for meta in vector_metadata
                if source.lower() in meta.get("tags", []) 
                or source.lower() in meta.get("section", "").lower()
                or source.lower() in meta["text"].lower()
            ]
        else:
            selected_chunks = [meta["text"] for meta in vector_metadata]

        if len(selected_chunks) == 0:
            selected_chunks = [meta["text"] for meta in vector_metadata]

        context_text = "\n\n".join(selected_chunks[:10])

        # -----------------------------
        # Build LLM prompt
        # -----------------------------
        prompt = f"""
You are an expert educator. Generate EXACTLY {num_questions} MCQs.
Each MCQ must follow this strict format:

Question text
A. option1
B. option2
C. option3
D. option4
Correct Answer: A/B/C/D

Use only the following context:
{context_text}

User requested section: {source}
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )

        llm_text = response.choices[0].message.content
        mcqs = parse_mcq_text(llm_text)

        if len(mcqs) == 0:
            raise Exception("LLM returned no valid MCQs. Fix formatting.")

        # -----------------------------
        # Generate skill tags for each MCQ
        # -----------------------------
        for mcq in mcqs:
            mcq.skill_tags = generate_skill_tags(
                question=mcq.question,
                options=mcq.options,
                pdf_context=context_text
            )

        # Store quiz
        quiz_id = str(uuid.uuid4())
        QuizService.active_quizzes[quiz_id] = {
            "pdf_id": pdf_id,
            "questions": mcqs
        }

        return {
            "quiz_id": quiz_id,
            "pdf_id": pdf_id,
            "mcqs": [mcq.model_dump() for mcq in mcqs]
        }

    # ----------------------------------------------------------
    #                 QUIZ SUBMISSION
    # ----------------------------------------------------------
    @staticmethod
    def submit_quiz(quiz_id: str, user_answers: dict):
        if quiz_id not in QuizService.active_quizzes:
            return {"error": "Quiz ID not found"}

        quiz = QuizService.active_quizzes[quiz_id]
        questions = quiz["questions"]

        score = 0
        weak_topics = []
        detailed_results = []

        for mcq in questions:
            qid = mcq.id
            correct = mcq.correct
            user_ans = user_answers.get(qid, None)

            if user_ans == correct:
                score += 1
            else:
                # Use skill tags if available, else question text
                weak_topics.extend(mcq.skill_tags if mcq.skill_tags else [mcq.question])

            detailed_results.append({
                "id": qid,
                "question": mcq.question,
                "correct": correct,
                "user": user_ans,
                "skill_tags": mcq.skill_tags
            })

        return {
            "quiz_id": quiz_id,
            "pdf_id": quiz["pdf_id"],
            "score": score,
            "total_questions": len(questions),
            "weak_topics": list(set(weak_topics)),
            "questions": detailed_results,
            "improvement_advice": QuizService.generate_advice(weak_topics)
        }

    # ----------------------------------------------------------
    #                 ADVICE GENERATOR
    # ----------------------------------------------------------
    @staticmethod
    def generate_advice(weak_topics):
        """
        Generates human-friendly advice based on skill tags.
        Groups similar topics and returns 2-3 key areas to focus on.
        """
        if not weak_topics:
            return ["Excellent! You mastered all concepts."]
    
        # Flatten list if any element is a list (in case some weak_topics are skill_tag lists)
        flat_topics = []
        for w in weak_topics:
            if isinstance(w, list):
                flat_topics.extend(w)
            else:
                flat_topics.append(w)
    
        # Deduplicate
        unique_topics = list(set(flat_topics))
    
        # Pick top 3 topics (you can modify to pick more)
        top_topics = unique_topics[:3]
    
        return [f"Review: {topic}" for topic in top_topics]
