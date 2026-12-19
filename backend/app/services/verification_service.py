from sqlalchemy.orm import Session

from app.models.verification_session import VerificationSession
from app.models.claim import Claim
from app.models.evidence import Evidence
from app.models.document import Document

from ml_pipeline.claim_extraction.extractor import ClaimExtractor


class VerificationService:
    def __init__(self):
        self.extractor = ClaimExtractor()
        self.pipeline = None

    def verify_text(self, input_text: str, db: Session):
        claims = self.extractor.extract_claims(input_text)

        session = VerificationSession(
            input_text=input_text,
            status="processing",
            total_claims=len(claims),
            supported_claims=0,
            contradicted_claims=0,
            unsupported_claims=0
        )

        db.add(session)
        db.flush()

        for item in claims:
            if self.pipeline is None:
                from ml_pipeline.verification.pipeline import VerificationPipeline
                self.pipeline = VerificationPipeline()
            result = self.pipeline.verify_claim(item["claim_text"])

            claim = Claim(
                session_id=session.id,
                claim_text=item["claim_text"],
                claim_index=item["claim_index"],
                verdict=result["verdict"],
                confidence=result["confidence"],
                explanation=(
                    "Evidence comparison requires review."
                    if result["needs_review"]
                    else "Verdict estimated using retrieved document evidence."
                )
            )

            db.add(claim)
            db.flush()

            for evidence_item in result["evidence"]:
                evidence = Evidence(
                    claim_id=claim.id,
                    document_id=evidence_item["document_id"],
                    chunk_id=evidence_item["chunk_id"],
                    evidence_text=evidence_item["evidence_text"],
                    source_name=db.get(Document, evidence_item["document_id"]).filename,
                    page_number=evidence_item["page_number"],
                    relevance_score=evidence_item["similarity_score"],
                    nli_label=evidence_item["nli_label"],
                    nli_score=evidence_item["confidence"]
                )
                db.add(evidence)

            if result["verdict"] == "Supported":
                session.supported_claims += 1
            elif result["verdict"] == "Contradicted":
                session.contradicted_claims += 1
            else:
                session.unsupported_claims += 1

        session.status = "completed"
        db.commit()
        db.refresh(session)

        return session


if __name__ == "__main__":
    print("Verification service module created successfully.")




