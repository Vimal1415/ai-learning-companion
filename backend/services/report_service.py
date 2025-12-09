# backend/services/report_service.py

from collections import defaultdict
from backend.services.attempt_service import get_attempts_by_user

def generate_user_report(user_id: str):
    attempts = get_attempts_by_user(user_id)

    if not attempts:
        return {"error": "No attempts found for this user."}

    topic_stats = defaultdict(lambda: {"right": 0, "wrong": 0})
    difficulty_stats = defaultdict(lambda: {"right": 0, "wrong": 0})

    for a in attempts:
        # topic analysis
        for tag in a.skill_tags:
            if a.correct:
                topic_stats[tag]["right"] += 1
            else:
                topic_stats[tag]["wrong"] += 1

        # difficulty analysis
        diff = a.difficulty
        if a.correct:
            difficulty_stats[diff]["right"] += 1
        else:
            difficulty_stats[diff]["wrong"] += 1

    # detect weak topics
    weak_topics = []
    for tag, stats in topic_stats.items():
        total = stats["right"] + stats["wrong"]
        accuracy = round(stats["right"] / total, 2) if total else 0

        if stats["wrong"] > stats["right"]:
            weak_topics.append({
                "topic": tag,
                "accuracy": accuracy,
                "recommendation": f"Revise topic '{tag}' — high error rate."
            })

    return {
        "user_id": user_id,
        "total_attempts": len(attempts),
        "weak_topics": weak_topics,
        "topic_breakdown": topic_stats,
        "difficulty_breakdown": difficulty_stats,
    }
