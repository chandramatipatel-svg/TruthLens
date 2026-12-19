from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from app.database.connection import Base


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)

    claim_id = Column(
        Integer,
        ForeignKey("claims.id"),
        nullable=False,
        index=True
    )

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=False
    )

    chunk_id = Column(
        Integer,
        ForeignKey("document_chunks.id"),
        nullable=True
    )

    evidence_text = Column(Text, nullable=False)
    source_name = Column(String(255), nullable=False)
    page_number = Column(Integer, nullable=True)

    relevance_score = Column(Float, nullable=True)
    nli_label = Column(String(30), nullable=True)
    nli_score = Column(Float, nullable=True)
