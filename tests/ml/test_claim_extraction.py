from ml_pipeline.claim_extraction.sentence_splitter import split_sentences
from ml_pipeline.claim_extraction.extractor import ClaimExtractor


def test_sentence_splitter():
    text = "AI is useful. ML is a subset of AI."
    assert split_sentences(text) == [
        "AI is useful.",
        "ML is a subset of AI."
    ]


def test_claim_extractor():
    text = "Machine Learning is a subset of AI. Is AI useful?"
    claims = ClaimExtractor().extract_claims(text)
    assert len(claims) == 1
    assert claims[0]["claim_text"] == "Machine Learning is a subset of AI."
