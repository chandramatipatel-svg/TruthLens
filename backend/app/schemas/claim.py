from typing import Optional
from pydantic import BaseModel, ConfigDict


class ClaimResponse(BaseModel):
    id: int
    session_id: int
    claim_text: str
    claim_index: int
    verdict: str
    confidence: Optional[float] = None
    explanation: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
