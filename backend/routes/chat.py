from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from bson import ObjectId

from database import documents_collection
from dependencies import get_current_user
from services.chat_service import ask_question

router = APIRouter()


class ChatRequest(BaseModel):
    question: str


@router.post("/{document_id}")
async def chat_with_document(
    document_id: str,
    request: ChatRequest,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document id.")

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "user_id": str(current_user["_id"])
    })

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    question = request.question.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    # Gemini call is blocking; run it off the event loop
    answer = await run_in_threadpool(ask_question, document["text"], question)

    return {
        "document_id": document_id,
        "question": question,
        "answer": answer
    }
