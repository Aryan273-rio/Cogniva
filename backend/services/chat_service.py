from services.llm_service import generate_text
from services.text_utils import chunk_text, top_chunks

CONTEXT_CHUNKS = 4
REFUSAL = "I couldn't find that information in this document."


def ask_question(document_text: str, question: str) -> str:
    # Send only the most relevant parts of the document, not the whole thing.
    context = "\n\n".join(top_chunks(chunk_text(document_text), question, k=CONTEXT_CHUNKS))

    prompt = f"""You are Cogniva AI, an intelligent study assistant.

Your task is to answer ONLY using the study material below.

If the answer is not present in the study material,
reply exactly:

"{REFUSAL}"

Study Material:

{context}


Student Question:

{question}


Instructions:

- Answer clearly.
- Use bullet points whenever appropriate.
- Keep answers concise.
- Do not make up information.
- Do not answer from outside knowledge unless the document explicitly mentions it.
"""

    return generate_text(prompt, max_output_tokens=1024, temperature=0.2)
