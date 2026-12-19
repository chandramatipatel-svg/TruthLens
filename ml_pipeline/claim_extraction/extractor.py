from ml_pipeline.claim_extraction.sentence_splitter import split_sentences


class ClaimExtractor:
    def extract_claims(self, text: str) -> list[dict]:
        sentences = split_sentences(text)
        claims = []

        for sentence in sentences:
            if len(sentence.split()) < 4:
                continue

            if sentence.endswith("?"):
                continue

            claims.append({
                "claim_index": len(claims),
                "claim_text": sentence
            })

        return claims


if __name__ == "__main__":
    sample_text = """
    Artificial Intelligence can process natural language.
    The Earth revolves around the Sun.
    Is the Earth flat?
    TruthLens verifies claims using document evidence.
    """

    extractor = ClaimExtractor()
    results = extractor.extract_claims(sample_text)

    for claim in results:
        print(claim)
