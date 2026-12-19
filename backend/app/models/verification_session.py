from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, Text
from app.database.connection import Base


class VerificationSession(Base):
    __tablename__ = "verification_sessions"

    id = Column(Integer, primary_key=True, index=True)
    input_text = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    total_claims = Column(Integer, default=0)
    supported_claims = Column(Integer, default=0)
    contradicted_claims = Column(Integer, default=0)
    unsupported_claims = Column(Integer, default=0)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
