from ml_pipeline.verification.pipeline import VerificationPipeline


class FakeRetriever:
    def build_index(self):
        return 1

    def save_index(self):
        pass

    def search(self, claim, top_k=5):
        return [{
            "chunk_id": 1,
            "document_id": 1,
            "page_number": None,
            "content": "Machine Learning is a subset of Artificial Intelligence.",
            "similarity_score": 0.90
        }]


class FakeVerifier:
    def verify(self, claim, evidence):
        if claim == evidence:
            return {
                "verdict": "Supported",
                "confidence": 1.0,
                "nli_label": "entailment",
                "scores": {"entailment": 1.0},
                "exact_match": True
            }

        return {
            "verdict": "Contradicted",
            "confidence": 0.99,
            "nli_label": "contradiction",
            "scores": {"contradiction": 0.99},
            "exact_match": False
        }


def make_pipeline():
    pipeline = VerificationPipeline.__new__(VerificationPipeline)
    pipeline.retriever = FakeRetriever()
    pipeline.verifier = FakeVerifier()
    return pipeline


def test_supported_claim():
    pipeline = make_pipeline()
    result = pipeline.verify_claim(
        "Machine Learning is a subset of Artificial Intelligence."
    )
    assert result["verdict"] == "Supported"


def test_contradicted_claim():
    pipeline = make_pipeline()
    result = pipeline.verify_claim(
        "Machine Learning is not a subset of Artificial Intelligence."
    )
    assert result["verdict"] == "Contradicted"


def test_unsupported_claim_without_evidence():
    pipeline = make_pipeline()
    pipeline.retriever.search = lambda claim, top_k=5: []
    result = pipeline.verify_claim("The Moon is made of cheese.")
    assert result["verdict"] == "Unsupported"
