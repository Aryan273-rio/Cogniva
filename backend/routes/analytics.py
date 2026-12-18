from bson import ObjectId
from fastapi import APIRouter, Depends

from database import (
    documents_collection,
    quizzes_collection,
    quiz_attempts_collection
)
from dependencies import get_current_user

router = APIRouter()


@router.get("/")
async def get_analytics(current_user=Depends(get_current_user)):
    user_id = str(current_user["_id"])

    total_documents = await documents_collection.count_documents({"user_id": user_id})
    total_quizzes = await quizzes_collection.count_documents({"user_id": user_id})

    attempts = await quiz_attempts_collection.find(
        {"user_id": user_id}
    ).sort("submitted_at", -1).to_list(length=1000)

    if not attempts:
        return {
            "total_documents": total_documents,
            "total_quizzes": total_quizzes,
            "quizzes_attempted": 0,
            "average_score": 0,
            "highest_score": 0,
            "lowest_score": 0,
            "recent_attempts": []
        }

    percentages = [a["percentage"] for a in attempts]

    # Look up document names in one query instead of one per attempt (N+1 fix)
    doc_ids = set()
    for a in attempts:
        if ObjectId.is_valid(a["document_id"]):
            doc_ids.add(ObjectId(a["document_id"]))

    names = {}
    if doc_ids:
        async for doc in documents_collection.find(
            {"_id": {"$in": list(doc_ids)}},
            {"filename": 1}
        ):
            names[str(doc["_id"])] = doc["filename"]

    recent_attempts = [
        {
            "quiz_id": a["quiz_id"],
            "document_name": names.get(a["document_id"], "Unknown Document"),
            "score": a["score"],
            "total": a["total"],
            "percentage": a["percentage"],
            "submitted_at": a["submitted_at"]
        }
        for a in attempts[:5]
    ]

    return {
        "total_documents": total_documents,
        "total_quizzes": total_quizzes,
        "quizzes_attempted": len(attempts),
        "average_score": round(sum(percentages) / len(percentages), 2),
        "highest_score": max(percentages),
        "lowest_score": min(percentages),
        "recent_attempts": recent_attempts
    }
