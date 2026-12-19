from services.llm_service import generate_text
from services.text_utils import chunk_text, top_chunks

CONTEXT_CHUNKS = 4
MAX_HISTORY_CHARS = 1200
REFUSAL = "I couldn't find that information in this document."


def _history_block(history: list[dict]) -> str:
    if not history:
        return ""
    lines = []
    for message in history:
        speaker = "Student" if message.get("role") == "user" else "Tutor"
        content = (message.get("content") or "")[:MAX_HISTORY_CHARS]
        lines.append(f"{speaker}: {content}")
    return (
        "Earlier in this conversation (for context only; still answer from the study material):\n"
        + "\n".join(lines)
        + "\n\n"
    )


def ask_question(document_text: str, question: str, history: list[dict] | None = None) -> str:
    # Send only the most relevant passages, not the whole document
    context = "\n\n".join(top_chunks(chunk_text(document_text), question, k=CONTEXT_CHUNKS))

    prompt = f"""You are Cogniva AI, a study tutor.

Answer ONLY using the study material below. If the answer is not in the material, reply exactly:
"{REFUSAL}"

Formatting rules:
- Write in Markdown. Use short paragraphs and bullet points where they help.
- Write all mathematical expressions in LaTeX: $...$ for inline maths and $$...$$ for display maths.
- Do not make up information.

Study material:
{context}

{_history_block(history or [])}Student question:
{question}
"""
    return generate_text(prompt, max_output_tokens=1200, temperature=0.2)