from bson import ObjectId
from fastapi import APIRouter, Depends

from database import documents_collection, quizzes_collection, quiz_attempts_collection
from dependencies import get_current_user
from services.topic_stats import compute_topic_stats, is_weak

router = APIRouter()


def _percent(value: float) -> int:
    return round(value * 100)


@router.get("/")
async def get_analytics(current_user: dict = Depends(get_current_user)):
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
            "recent_attempts": [],
            "topics": [],
            "weak_topics": [],
        }

    # One query for all document names
    doc_ids = {
        ObjectId(a["document_id"]) for a in attempts if ObjectId.is_valid(a["document_id"])
    }
    names = {}
    if doc_ids:
        async for doc in documents_collection.find(
            {"_id": {"$in": list(doc_ids)}}, {"filename": 1}
        ):
            names[str(doc["_id"])] = doc["filename"]

    percentages = [a["percentage"] for a in attempts]

    recent_attempts = [
        {
            "quiz_id": a["quiz_id"],
            "document_name": names.get(a["document_id"], "Unknown Document"),
            "score": a["score"],
            "total": a["total"],
            "percentage": a["percentage"],
            "submitted_at": a["submitted_at"],
        }
        for a in attempts[:5]
    ]

    # Accuracy across all documents
    topics = [
        {
            "topic": stat["topic"],
            "accuracy": _percent(stat["accuracy"]),
            "correct": stat["correct"],
            "total": stat["total"],
        }
        for stat in compute_topic_stats(attempts)
    ]

    # Weak topics are tracked per document, so each can be practised on its own
    attempts_by_document: dict[str, list[dict]] = {}
    for attempt in attempts:
        attempts_by_document.setdefault(attempt["document_id"], []).append(attempt)

    weak_topics = []
    for document_id, document_attempts in attempts_by_document.items():
        for stat in compute_topic_stats(document_attempts):
            if is_weak(stat):
                weak_topics.append({
                    "document_id": document_id,
                    "document_name": names.get(document_id, "Unknown Document"),
                    "topic": stat["topic"],
                    "accuracy": _percent(stat["accuracy"]),
                    "correct": stat["correct"],
                    "total": stat["total"],
                })
    weak_topics.sort(key=lambda item: item["accuracy"])

    return {
        "total_documents": total_documents,
        "total_quizzes": total_quizzes,
        "quizzes_attempted": len(attempts),
        "average_score": round(sum(percentages) / len(percentages), 2),
        "highest_score": max(percentages),
        "lowest_score": min(percentages),
        "recent_attempts": recent_attempts,
        "topics": topics,
        "weak_topics": weak_topics[:6],
    }