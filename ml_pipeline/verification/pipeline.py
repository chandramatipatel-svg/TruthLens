from ml_pipeline.retrieval.retriever import DocumentRetriever
from ml_pipeline.verification.nli_verifier import NLIVerifier


class VerificationPipeline:
    MIN_RELEVANCE_SCORE = 0.45

    def __init__(self):
        self.retriever = DocumentRetriever()
        self.verifier = NLIVerifier()

        if not self.retriever.load_index():
            self.retriever.build_index()
            self.retriever.save_index()

    def verify_claim(self, claim: str, top_k: int = 5) -> dict:
        self.retriever.build_index()
        self.retriever.save_index()

        retrieved = self.retriever.search(claim, top_k=top_k)

        # Ignore evidence that is not sufficiently relevant.
        retrieved = [
            item for item in retrieved
            if item["similarity_score"] >= self.MIN_RELEVANCE_SCORE
        ]

        if not retrieved:
            return {
                "claim": claim,
                "verdict": "Unsupported",
                "confidence": 0.0,
                "needs_review": True,
                "evidence": []
            }

        evidence_results = []

        for item in retrieved:
            result = self.verifier.verify(claim, item["content"])

            evidence_results.append({
                "chunk_id": item["chunk_id"],
                "document_id": item["document_id"],
                "page_number": item["page_number"],
                "evidence_text": item["content"],
                "similarity_score": item["similarity_score"],
                **result
            })

        verdicts = {item["verdict"] for item in evidence_results}

        if "Supported" in verdicts and "Contradicted" in verdicts:
            verdict = "Unsupported"
            needs_review = True
            confidence = 0.0
        else:
            best = max(evidence_results, key=lambda item: item["confidence"])
            verdict = best["verdict"]
            confidence = best["confidence"]
            needs_review = verdict == "Unsupported"

        return {
            "claim": claim,
            "verdict": verdict,
            "confidence": confidence,
            "needs_review": needs_review,
            "evidence": evidence_results
        }
