from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from database import documents_collection
from dependencies import get_current_user
from services.ai_service import generate_summary

router = APIRouter()


@router.post("/summary/{document_id}")
async def create_summary(
    document_id: str,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document id.")

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "user_id": str(current_user["_id"])
    })

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        # Gemini call is blocking; run it off the event loop
        summary = await run_in_threadpool(generate_summary, document["text"])
    except Exception:
        raise HTTPException(status_code=502, detail="AI service unavailable. Try again.")

    await documents_collection.update_one(
        {"_id": document["_id"]},
        {"$set": {"summary": summary}}
    )

    return {"message": "Summary Generated", "summary": summary}
