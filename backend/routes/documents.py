from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from config import settings
from database import (
    chat_sessions_collection,
    documents_collection,
    flashcards_collection,
    quiz_attempts_collection,
    quizzes_collection,
)
from dependencies import get_current_user
from services.pdf_service import PDFError, extract_text_from_pdf

router = APIRouter()

PDF_MAGIC = b"%PDF-"
MAX_UPLOAD_BYTES = settings.MAX_UPLOAD_MB * 1024 * 1024
MAX_TEXT_CHARS = 900_000  # MongoDB documents are capped at 16 MB


def _valid_id(document_id: str) -> ObjectId:
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document id.")
    return ObjectId(document_id)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    # Read at most one byte past the limit so we can detect oversized files
    pdf_bytes = await file.read(MAX_UPLOAD_BYTES + 1)

    if len(pdf_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File is too large (maximum is {settings.MAX_UPLOAD_MB} MB).",
        )

    # Check the file signature, not the client-supplied content type
    if not pdf_bytes.startswith(PDF_MAGIC):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    try:
        # PyMuPDF is CPU-bound; keep it off the event loop
        extracted_text = await run_in_threadpool(extract_text_from_pdf, pdf_bytes)
    except PDFError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found. Scanned PDFs are not supported yet.",
        )

    if len(extracted_text) > MAX_TEXT_CHARS:
        raise HTTPException(status_code=400, detail="This document has too much text.")

    result = await documents_collection.insert_one({
        "user_id": str(current_user["_id"]),
        "filename": file.filename or "document.pdf",
        "text": extracted_text,
        "summary": "",
        "created_at": datetime.now(timezone.utc),
    })

    return {
        "message": "PDF uploaded successfully",
        "document_id": str(result.inserted_id),
        "filename": file.filename,
    }


@router.get("/")
async def get_documents(current_user: dict = Depends(get_current_user)):
    user_id = str(current_user["_id"])

    # Projection: don't load the full text just to list documents
    documents = await documents_collection.find(
        {"user_id": user_id},
        {"text": 0},
    ).sort("created_at", -1).to_list(length=500)

    # One query for all quiz flags instead of one query per document
    document_ids = [str(d["_id"]) for d in documents]
    quizzed_ids = set()
    if document_ids:
        async for quiz in quizzes_collection.find(
            {"user_id": user_id, "document_id": {"$in": document_ids}},
            {"document_id": 1},
        ):
            quizzed_ids.add(quiz["document_id"])

    return [
        {
            "id": str(d["_id"]),
            "filename": d["filename"],
            "summary": d.get("summary", ""),
            "has_quiz": str(d["_id"]) in quizzed_ids,
            "created_at": d["created_at"],
        }
        for d in documents
    ]


@router.get("/{document_id}")
async def get_document(
    document_id: str,
    current_user: dict = Depends(get_current_user),
):
    object_id = _valid_id(document_id)
    user_id = str(current_user["_id"])

    document = await documents_collection.find_one({
        "_id": object_id,
        "user_id": user_id,
    })

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    quiz = await quizzes_collection.find_one({
        "document_id": document_id,
        "user_id": user_id,
    })

    return {
        "id": str(document["_id"]),
        "filename": document["filename"],
        "text": document["text"],
        "summary": document.get("summary", ""),
        "has_quiz": quiz is not None,
        "created_at": document["created_at"],
    }


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: dict = Depends(get_current_user),
):
    object_id = _valid_id(document_id)
    user_id = str(current_user["_id"])

    result = await documents_collection.delete_one({
        "_id": object_id,
        "user_id": user_id,
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Clean up everything that points at this document, so no orphaned data remains
    scope = {"document_id": document_id, "user_id": user_id}
    await quizzes_collection.delete_many(scope)
    await quiz_attempts_collection.delete_many(scope)
    await flashcards_collection.delete_many(scope)
    await chat_sessions_collection.delete_many(scope)

    return {"message": "Document deleted successfully"}