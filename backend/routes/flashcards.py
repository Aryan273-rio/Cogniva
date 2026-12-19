from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from database import documents_collection, flashcards_collection
from dependencies import get_current_user
from services.flashcard_service import generate_flashcards

router = APIRouter()


def _check_id(value: str):
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid document id.")


@router.post("/generate/{document_id}")
async def generate_document_flashcards(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    _check_id(document_id)
    user_id = str(current_user["_id"])

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "user_id": user_id
    })
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    existing = await flashcards_collection.find_one({
        "document_id": document_id,
        "user_id": user_id
    })
    if existing:
        return {
            "flashcards_id": str(existing["_id"]),
            "flashcards": existing["flashcards"]
        }

    flashcards = await run_in_threadpool(generate_flashcards, document["text"])
    if not flashcards:
        raise HTTPException(status_code=500, detail="Unable to generate flashcards.")

    result = await flashcards_collection.insert_one({
        "user_id": user_id,
        "document_id": document_id,
        "flashcards": flashcards,
        "saved": [],
        "created_at": datetime.now(timezone.utc)
    })

    return {
        "flashcards_id": str(result.inserted_id),
        "flashcards": flashcards
    }


@router.get("/{document_id}")
async def get_flashcards(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    flashcards = await flashcards_collection.find_one({
        "document_id": document_id,
        "user_id": str(current_user["_id"])
    })
    if not flashcards:
        raise HTTPException(status_code=404, detail="Flashcards not found.")

    return {
        "flashcards_id": str(flashcards["_id"]),
        "flashcards": flashcards["flashcards"]
    }


@router.get("/{document_id}/saved")
async def get_saved_cards(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    record = await flashcards_collection.find_one(
        {"document_id": document_id, "user_id": str(current_user["_id"])},
        {"saved": 1},
    )
    if not record:
        return {"saved": []}
    return {"saved": record.get("saved", [])}


@router.post("/{document_id}/saved/{card_index}")
async def save_card(
    document_id: str,
    card_index: int,
    current_user: dict = Depends(get_current_user)
):
    _check_id(document_id)
    user_id = str(current_user["_id"])

    record = await flashcards_collection.find_one({
        "document_id": document_id,
        "user_id": user_id
    })
    if not record:
        raise HTTPException(status_code=404, detail="Flashcards not found.")

    cards = record["flashcards"]
    if card_index < 0 or card_index >= len(cards):
        raise HTTPException(status_code=400, detail="Invalid flashcard index.")

    card = cards[card_index]
    entry = {
        "index": card_index,
        "question": card["question"],
        "answer": card["answer"],
        "saved_at": datetime.now(timezone.utc),
    }

    # Only add the card if it isn't already saved
    await flashcards_collection.update_one(
        {"_id": record["_id"], "saved.index": {"$ne": card_index}},
        {"$push": {"saved": entry}},
    )
    return {"message": "Card saved."}


@router.delete("/{document_id}/saved/{card_index}")
async def unsave_card(
    document_id: str,
    card_index: int,
    current_user: dict = Depends(get_current_user)
):
    result = await flashcards_collection.update_one(
        {"document_id": document_id, "user_id": str(current_user["_id"])},
        {"$pull": {"saved": {"index": card_index}}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Flashcards not found.")
    return {"message": "Card removed from saved."}


@router.delete("/{document_id}")
async def delete_flashcards(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    result = await flashcards_collection.delete_one({
        "document_id": document_id,
        "user_id": str(current_user["_id"])
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Flashcards not found.")
    return {"message": "Flashcards deleted successfully."}