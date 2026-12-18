import json

from services.llm_service import generate_text, parse_json
from services.text_utils import chunk_text, sample_chunks

NUM_CARDS = 15
CONTEXT_CHARS = 30_000


def _prompt(material: str) -> str:
    return f"""You are an expert teacher.

Generate exactly {NUM_CARDS} flashcards from the study material below.

Rules:
1. Questions should cover important concepts.
2. Answers should be short (1-3 sentences).
3. Only use information from the material.
4. Return ONLY a JSON array. No markdown, no explanation.

Format:
[{{"question": "...", "answer": "..."}}]

Study Material:

{material}
"""


def generate_flashcards(document_text: str) -> list[dict]:
    material = "\n\n".join(sample_chunks(chunk_text(document_text), CONTEXT_CHARS))

    raw = generate_text(_prompt(material), json_mode=True, max_output_tokens=3000)

    try:
        parsed = parse_json(raw)
    except json.JSONDecodeError:
        return []

    if not isinstance(parsed, list):
        return []

    cards: list[dict] = []
    seen: set[str] = set()

    for item in parsed:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question", "")).strip()
        answer = str(item.get("answer", "")).strip()
        if not question or not answer or question.lower() in seen:
            continue
        seen.add(question.lower())
        cards.append({"question": question, "answer": answer})

    return cards[:NUM_CARDS]
