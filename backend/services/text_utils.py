import re

CHUNK_CHARS = 12_000

STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "any", "can",
    "was", "were", "has", "have", "had", "with", "this", "that", "from",
    "they", "them", "their", "what", "which", "who", "how", "why", "when",
    "where", "does", "did", "its", "into", "about", "your", "will", "would",
    "should", "could", "there", "here", "than", "then", "also", "just",
}


def chunk_text(text: str, size: int = CHUNK_CHARS) -> list[str]:
    """Split on paragraph or word boundaries so no chunk exceeds `size` characters."""
    text = text.strip()
    chunks: list[str] = []

    while len(text) > size:
        cut = text.rfind("\n\n", 0, size)
        if cut < size // 2:
            cut = text.rfind(" ", 0, size)
        if cut <= 0:
            cut = size
        chunks.append(text[:cut].strip())
        text = text[cut:].strip()

    if text:
        chunks.append(text)
    return chunks


def sample_chunks(chunks: list[str], max_chars: int) -> list[str]:
    """
    If the document is too big for one prompt, pick evenly spaced chunks so the
    sample covers the whole document instead of only its first pages.
    """
    total_chars = sum(len(c) for c in chunks)
    if total_chars <= max_chars or len(chunks) <= 1:
        return chunks

    avg = total_chars / len(chunks)
    k = max(1, min(len(chunks), int(max_chars // avg)))
    if k == 1:
        return [chunks[0]]

    indices = sorted({round(i * (len(chunks) - 1) / (k - 1)) for i in range(k)})
    return [chunks[i] for i in indices]


def _tokens(text: str) -> set[str]:
    return {
        w for w in re.findall(r"[a-z0-9]+", text.lower())
        if len(w) > 2 and w not in STOPWORDS
    }


def top_chunks(chunks: list[str], query: str, k: int = 4) -> list[str]:
    """Return the k chunks sharing the most keywords with the query, in document order."""
    if len(chunks) <= k:
        return chunks

    query_terms = _tokens(query)
    if not query_terms:
        return chunks[:k]

    scored = [(len(query_terms & _tokens(c)), i) for i, c in enumerate(chunks)]
    best = sorted(scored, key=lambda s: (-s[0], s[1]))[:k]
    if best[0][0] == 0:
        return chunks[:k]

    return [chunks[i] for _, i in sorted(best, key=lambda s: s[1])]
