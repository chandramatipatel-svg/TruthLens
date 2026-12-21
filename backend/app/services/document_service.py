from pathlib import Path
from uuid import uuid4

import fitz
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from ml_pipeline.document_processing.chunker import chunk_text

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UPLOAD_DIR = PROJECT_ROOT / "storage" / "uploads"


async def process_document(file: UploadFile, db: Session):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported.")

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    file_type = extension.lstrip(".")
    target_dir = UPLOAD_DIR / file_type
    target_dir.mkdir(parents=True, exist_ok=True)

    saved_name = f"{uuid4().hex}{extension}"
    file_path = target_dir / saved_name

    try:
        page_texts = []

        if file_type == "pdf":
            with fitz.open(stream=content, filetype="pdf") as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    page_texts.append((page_number, page.get_text()))
            extracted_text = "\n".join(text for _, text in page_texts)
        else:
            extracted_text = content.decode("utf-8-sig")
            page_texts.append((None, extracted_text))

        file_path.write_bytes(content)

        document = Document(
            filename=filename,
            file_type=file_type,
            file_path=str(file_path),
            status="processed",
            extracted_text=extracted_text
        )

        db.add(document)
        db.flush()

        chunk_index = 0
        for page_number, page_text in page_texts:
            for chunk in chunk_text(page_text):
                db.add(DocumentChunk(
                    document_id=document.id,
                    chunk_index=chunk_index,
                    content=chunk,
                    page_number=page_number
                ))
                chunk_index += 1

        db.commit()
        db.refresh(document)

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Document processing failed.")

    # Refresh the same retriever instance used by the verification API.
    try:
        from app.api.endpoints.verification import service
        if service.pipeline is None:
            from ml_pipeline.verification.pipeline import VerificationPipeline
            service.pipeline = VerificationPipeline()
        service.pipeline.retriever.build_index()
        service.pipeline.retriever.save_index()
    except Exception:
        document.status = "index_refresh_failed"
        db.commit()
        db.refresh(document)

    return document
