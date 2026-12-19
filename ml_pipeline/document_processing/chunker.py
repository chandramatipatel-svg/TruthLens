def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size.")

    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start
        current_length = 0

        while end < len(words):
            word_length = len(words[end])
            separator = 1 if end > start else 0

            if current_length + separator + word_length > chunk_size and end > start:
                break

            current_length += separator + word_length
            end += 1

        chunks.append(" ".join(words[start:end]))

        if end >= len(words):
            break

        next_start = end
        overlap_length = 0

        while next_start > start:
            word_length = len(words[next_start - 1])
            separator = 1 if overlap_length > 0 else 0

            if overlap_length + separator + word_length > overlap:
                break

            overlap_length += separator + word_length
            next_start -= 1

        start = next_start if next_start > start else end

    return chunks
