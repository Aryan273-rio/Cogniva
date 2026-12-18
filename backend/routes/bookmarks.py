from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError

from database import bookmarks_collection, flashcards_collection
from dependencies import get_current_user

router = APIRouter()


@router.post("/{document_id}/{card_index}")
async def bookmark_flashcard(
    document_id: str,
    card_index: int,
    current_user: dict = Depends(get_current_user),
):
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document id.")

    user_id = str(current_user["_id"])

    flashcard_document = await flashcards_collection.find_one({
        "document_id": document_id,
        "user_id": user_id,
    })

    if not flashcard_document:
        raise HTTPException(status_code=404, detail="Flashcards not found.")

    flashcards = flashcard_document["flashcards"]

    if card_index < 0 or card_index >= len(flashcards):
        raise HTTPException(status_code=400, detail="Invalid flashcard index.")

    card = flashcards[card_index]

    try:
        # The unique index makes this safe against double-clicks
        await bookmarks_collection.insert_one({
            "user_id": user_id,
            "document_id": document_id,
            "card_index": card_index,
            "question": card["question"],
            "answer": card["answer"],
            "created_at": datetime.now(timezone.utc),
        })
    except DuplicateKeyError:
        return {"message": "Already bookmarked."}

    return {"message": "Bookmark added successfully."}


@router.get("/")
async def get_bookmarks(current_user: dict = Depends(get_current_user)):
    cursor = bookmarks_collection.find(
        {"user_id": str(current_user["_id"])}
    ).sort("created_at", -1)

    bookmarks = [
        {
            "id": str(b["_id"]),
            "document_id": b["document_id"],
            "card_index": b["card_index"],
            "question": b["question"],
            "answer": b["answer"],
            "created_at": b["created_at"],
        }
        async for b in cursor
    ]

    return {"bookmarks": bookmarks}


@router.delete("/{bookmark_id}")
async def delete_bookmark(
    bookmark_id: str,
    current_user: dict = Depends(get_current_user),
):
    if not ObjectId.is_valid(bookmark_id):
        raise HTTPException(status_code=400, detail="Invalid bookmark id.")

    result = await bookmarks_collection.delete_one({
        "_id": ObjectId(bookmark_id),
        "user_id": str(current_user["_id"]),
    })

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Bookmark not found.")

    return {"message": "Bookmark deleted successfully."}
