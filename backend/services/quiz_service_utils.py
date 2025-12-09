import uuid
from backend.models.question import MCQ

def parse_mcq_text(llm_text: str):
    """
    Parse MCQs from LLM output.
    """
    blocks = llm_text.strip().split("\n\n")
    mcqs = []

    for block in blocks:
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if len(lines) < 6:
            continue

        q = lines[0]
        opts = [lines[1][3:], lines[2][3:], lines[3][3:], lines[4][3:]]
        correct = lines[5].replace("Correct Answer:", "").strip()

        mcqs.append(MCQ(
            id=str(uuid.uuid4()),
            question=q,
            options=opts,
            correct=correct,
            skill_tags=[],
            difficulty="medium"
        ))

    return mcqs
