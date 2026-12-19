from app.database.connection import Base, engine
from app.models import (
    Document,
    DocumentChunk,
    VerificationSession,
    Claim,
    Evidence,
)


def init_database():
    Base.metadata.create_all(bind=engine)
    print("TruthLens database initialized successfully!")
    print("Created tables:")
    for table in Base.metadata.sorted_tables:
        print(f"- {table.name}")


if __name__ == "__main__":
    init_database()
