from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class VerificationRequest(BaseModel):
    input_text: str


class EvidenceDetail(BaseModel):
    id: int
    document_id: int
    chunk_id: Optional[int] = None
    evidence_text: str
    source_name: str
    page_number: Optional[int] = None
    relevance_score: Optional[float] = None
    nli_label: Optional[str] = None
    nli_score: Optional[float] = None


class ClaimDetail(BaseModel):
    id: int
    claim_text: str
    claim_index: int
    verdict: str
    confidence: Optional[float] = None
    explanation: Optional[str] = None
    evidence: list[EvidenceDetail] = Field(default_factory=list)


class VerificationResponse(BaseModel):
    id: int
    input_text: str
    status: str
    total_claims: int
    supported_claims: int
    contradicted_claims: int
    unsupported_claims: int
    created_at: Optional[datetime] = None
    claims: list[ClaimDetail] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
