import re


def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Split text into sentence-aware overlapping chunks."""

    if not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")

    sentences = re.split(r'(?<=[.!?])\s+|\n+', text.strip())
    sentences = [sentence.strip() for sentence in sentences if sentence.strip()]

    chunks = []
    current_sentences = []

    for sentence in sentences:
        candidate = " ".join(current_sentences + [sentence])

        if current_sentences and len(candidate) > chunk_size:
            chunks.append(" ".join(current_sentences))

            overlap_sentences = []
            overlap_length = 0

            for previous in reversed(current_sentences):
                extra_length = len(previous) + (1 if overlap_sentences else 0)

                if overlap_length + extra_length <= overlap:
                    overlap_sentences.insert(0, previous)
                    overlap_length += extra_length
                else:
                    break

            current_sentences = overlap_sentences

        current_sentences.append(sentence)

    if current_sentences:
        chunks.append(" ".join(current_sentences))

    return chunks
