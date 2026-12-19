import json

from services.llm_service import generate_text, parse_json
from services.text_utils import chunk_text, sample_chunks, top_chunks

NUM_QUESTIONS = 10
CONTEXT_CHARS = 30_000
FOCUS_CHUNKS = 6
MAX_TOPIC_LENGTH = 60


def _prompt(material: str, focus_topics: list[str] | None) -> str:
    focus_rule = ""
    if focus_topics:
        focus_rule = f"- Focus only on these topics: {', '.join(focus_topics)}.\n"

    return f"""You are an AI teacher.

Generate exactly {NUM_QUESTIONS} multiple choice questions from the study material.

Rules:
- Each question has exactly 4 options.
- "answer" must be copied EXACTLY from the options (the full option text, not a letter).
- "topic" is a short name (1 to 4 words) for the concept the question tests, such as "Krebs cycle".
- Questions must be answerable from the material only.
{focus_rule}- Return ONLY a JSON array. No markdown, no explanation.

Format:
[{{"question": "...", "options": ["...", "...", "...", "..."], "answer": "...", "topic": "..."}}]

Study material:

{material}
"""


def _normalize(raw) -> list[dict]:
    """Keep only well-formed questions. Converts letter answers ("A") to option text."""
    if not isinstance(raw, list):
        return []

    cleaned = []
    for item in raw:
        if not isinstance(item, dict):
            continue

        question = item.get("question")
        options = item.get("options")
        answer = item.get("answer")
        topic = item.get("topic")

        if not isinstance(question, str) or not question.strip():
            continue
        if not isinstance(options, list) or len(options) != 4:
            continue
        if not all(isinstance(o, str) and o.strip() for o in options):
            continue

        options = [o.strip() for o in options]
        if len(set(options)) != 4 or not isinstance(answer, str):
            continue

        answer = answer.strip()
        # The model sometimes returns "A" instead of the option text.
        if len(answer) == 1 and answer.upper() in "ABCD":
            answer = options["ABCD".index(answer.upper())]
        if answer not in options:
            continue

        if isinstance(topic, str) and topic.strip():
            topic = topic.strip()[:MAX_TOPIC_LENGTH]
        else:
            topic = "General"

        cleaned.append({
            "question": question.strip(),
            "options": options,
            "answer": answer,
            "topic": topic,
        })

    return cleaned


def generate_quiz(text: str, focus_topics: list[str] | None = None) -> list[dict]:
    if focus_topics:
        # Practice quizzes use only the passages that match the weak topics
        material = "\n\n".join(top_chunks(chunk_text(text), " ".join(focus_topics), k=FOCUS_CHUNKS))
    else:
        material = "\n\n".join(sample_chunks(chunk_text(text), CONTEXT_CHARS))

    raw = generate_text(_prompt(material, focus_topics), json_mode=True, max_output_tokens=4096)

    try:
        parsed = parse_json(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Model returned invalid JSON for the quiz") from exc

    questions = _normalize(parsed)
    if len(questions) < 5:
        raise ValueError("Not enough valid questions were generated")

    return questions[:NUM_QUESTIONS]