from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from app.database.connection import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("verification_sessions.id"),
        nullable=False,
        index=True
    )

    claim_text = Column(Text, nullable=False)
    claim_index = Column(Integer, nullable=False)

    verdict = Column(String(30), default="pending")
    confidence = Column(Float, nullable=True)
    explanation = Column(Text, nullable=True)
