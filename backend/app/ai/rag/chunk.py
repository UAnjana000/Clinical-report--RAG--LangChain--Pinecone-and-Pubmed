"""Tiny word-window chunker for abstracts and knowledge-graph text."""


def chunk_text(text: str, *, max_words: int = 180, overlap: int = 30) -> list[str]:
    words = text.split()
    if not words:
        return []
    if len(words) <= max_words:
        return [text.strip()]

    chunks: list[str] = []
    step = max(1, max_words - overlap)
    for start in range(0, len(words), step):
        window = words[start : start + max_words]
        if window:
            chunks.append(" ".join(window))
        if start + max_words >= len(words):
            break
    return chunks
