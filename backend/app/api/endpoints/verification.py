import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.claim import Claim
from app.models.evidence import Evidence
from app.models.verification_session import VerificationSession
from app.schemas.verification import VerificationRequest, VerificationResponse
from app.services.verification_service import VerificationService

logger = logging.getLogger(__name__)

router = APIRouter()
service = VerificationService()


def build_session_response(session, db):
    claims = db.query(Claim).filter(
        Claim.session_id == session.id
    ).order_by(Claim.claim_index).all()

    claim_results = []

    for claim in claims:
        evidence_rows = db.query(Evidence).filter(
            Evidence.claim_id == claim.id
        ).all()

        claim_results.append({
            "id": claim.id,
            "claim_text": claim.claim_text,
            "claim_index": claim.claim_index,
            "verdict": claim.verdict,
            "confidence": claim.confidence,
            "explanation": claim.explanation,
            "evidence": [
                {
                    "id": evidence.id,
                    "document_id": evidence.document_id,
                    "chunk_id": evidence.chunk_id,
                    "evidence_text": evidence.evidence_text,
                    "source_name": evidence.source_name,
                    "page_number": evidence.page_number,
                    "relevance_score": evidence.relevance_score,
                    "nli_label": evidence.nli_label,
                    "nli_score": evidence.nli_score
                }
                for evidence in evidence_rows
            ]
        })

    return {
        "id": session.id,
        "input_text": session.input_text,
        "status": session.status,
        "total_claims": session.total_claims,
        "supported_claims": session.supported_claims,
        "contradicted_claims": session.contradicted_claims,
        "unsupported_claims": session.unsupported_claims,
        "created_at": session.created_at,
        "claims": claim_results
    }


@router.post("/verify", response_model=VerificationResponse)
def verify_text(request: VerificationRequest, db: Session = Depends(get_db)):
    if not request.input_text.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")

    try:
        session = service.verify_text(request.input_text, db)
        return build_session_response(session, db)
    except Exception as error:
        logger.exception("Verification failed")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/history")
def get_history(db: Session = Depends(get_db)):
    sessions = db.query(VerificationSession).order_by(
        VerificationSession.created_at.desc()
    ).all()

    return [build_session_response(session, db) for session in sessions]


@router.get("/history/{session_id}")
def get_history_detail(session_id: int, db: Session = Depends(get_db)):
    session = db.query(VerificationSession).filter(
        VerificationSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Verification session not found.")

    return build_session_response(session, db)
