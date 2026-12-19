from typing import Optional
from pydantic import BaseModel, ConfigDict


class EvidenceResponse(BaseModel):
    id: int
    claim_id: int
    document_id: int
    chunk_id: Optional[int] = None
    evidence_text: str
    source_name: str
    page_number: Optional[int] = None
    relevance_score: Optional[float] = None
    nli_label: Optional[str] = None
    nli_score: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)
