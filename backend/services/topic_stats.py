"""
Accuracy per topic, calculated from saved quiz attempts.
A topic is weak when the student answers fewer than WEAK_THRESHOLD of its questions correctly.
"""

WEAK_THRESHOLD = 0.7
DEFAULT_TOPIC = "General"


def compute_topic_stats(attempts: list[dict]) -> list[dict]:
    totals: dict[str, dict] = {}

    for attempt in attempts:
        for result in attempt.get("results", []):
            topic = (result.get("topic") or DEFAULT_TOPIC).strip() or DEFAULT_TOPIC
            entry = totals.setdefault(topic, {"topic": topic, "correct": 0, "total": 0})
            entry["total"] += 1
            if result.get("is_correct"):
                entry["correct"] += 1

    for entry in totals.values():
        entry["accuracy"] = entry["correct"] / entry["total"]

    # Weakest first; ties go to the topic with more questions
    return sorted(totals.values(), key=lambda e: (e["accuracy"], -e["total"]))


def is_weak(stat: dict) -> bool:
    return stat["accuracy"] < WEAK_THRESHOLD


def weak_topic_names(attempts: list[dict]) -> list[str]:
    return [stat["topic"] for stat in compute_topic_stats(attempts) if is_weak(stat)]