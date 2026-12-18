from concurrent.futures import ThreadPoolExecutor

from services.llm_service import generate_text
from services.text_utils import chunk_text, sample_chunks

MAX_SUMMARY_CHUNKS = 12


def _summary_prompt(material: str) -> str:
    return f"""You are an AI study assistant.

Summarize the following study material.

Give:

1. Short Summary

2. Important Key Points

3. Important Definitions

4. Exam Tips

Text:

{material}
"""


def _notes_prompt(chunk: str) -> str:
    return f"""Extract the key facts, definitions and exam-relevant points from this part of a study document.
Use concise bullet points. Do not add information that is not in the text.

{chunk}
"""


def generate_summary(text: str) -> str:
    chunks = sample_chunks(chunk_text(text), max_chars=MAX_SUMMARY_CHUNKS * 12_000)

    if len(chunks) <= 1:
        return generate_text(_summary_prompt(chunks[0] if chunks else text), max_output_tokens=2048)

    # Map step: summarize chunks in parallel (order is preserved by map)
    with ThreadPoolExecutor(max_workers=4) as pool:
        notes = list(pool.map(
            lambda c: generate_text(_notes_prompt(c), max_output_tokens=1024),
            chunks,
        ))

    # Reduce step: combine the notes into the final structured summary
    return generate_text(_summary_prompt("\n\n".join(notes)), max_output_tokens=2048)
