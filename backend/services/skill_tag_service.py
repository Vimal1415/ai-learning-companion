# backend/services/skill_tag_service.py

from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_skill_tags(question: str, options: list, pdf_context: str = ""):
    """
    Generates 2-4 skill/topic tags for a question using the same LLM (Groq) as QuizService.
    """
    prompt = f"""
You are a classifier that produces 2-4 short skill/topic tags.

Question: {question}
Options: {options}
Context: {pdf_context}

Return ONLY a Python list of short topic tags.
Example: ["RAG Basics", "Retriever Role", "LLM Architecture"]
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )
        text = response.choices[0].message.content
        tags = eval(text)
        if isinstance(tags, list):
            return tags
    except Exception as e:
        print("Skill tag generation failed:", str(e))

    # fallback
    return ["General Concept"]
