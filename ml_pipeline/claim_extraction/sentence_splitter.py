import re


def split_sentences(text: str) -> list[str]:
    if not text or not text.strip():
        return []

    text = re.sub(r"\s+", " ", text.strip())

    sentences = re.split(r"(?<=[.!?])\s+", text)

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]
