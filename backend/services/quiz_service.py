import json

from services.llm_service import generate_text, parse_json
from services.text_utils import chunk_text, sample_chunks

NUM_QUESTIONS = 10
CONTEXT_CHARS = 30_000


def _prompt(material: str) -> str:
    return f"""You are an AI teacher.

Generate exactly {NUM_QUESTIONS} multiple choice questions from the study material.

Rules:
- Each question has exactly 4 options.
- "answer" must be copied EXACTLY from the options (the full option text, not a letter).
- Questions must be answerable from the material only.
- Return ONLY a JSON array. No markdown, no explanation.

Format:
[{{"question": "...", "options": ["...", "...", "...", "..."], "answer": "..."}}]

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

        cleaned.append({
            "question": question.strip(),
            "options": options,
            "answer": answer,
        })

    return cleaned


def generate_quiz(text: str) -> list[dict]:
    material = "\n\n".join(sample_chunks(chunk_text(text), CONTEXT_CHARS))

    raw = generate_text(_prompt(material), json_mode=True, max_output_tokens=4096)

    try:
        parsed = parse_json(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Model returned invalid JSON for the quiz") from exc

    questions = _normalize(parsed)
    if len(questions) < 5:
        raise ValueError("Not enough valid questions were generated")

    return questions[:NUM_QUESTIONS]
