from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from database import chat_sessions_collection, documents_collection
from dependencies import get_current_user
from services.chat_service import ask_question

router = APIRouter()

MAX_HISTORY_MESSAGES = 6
TITLE_LENGTH = 60


class QuestionIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def _valid_id(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid id.")
    return ObjectId(value)


async def _owned_session(session_id: str, user_id: str) -> dict:
    session = await chat_sessions_collection.find_one({
        "_id": _valid_id(session_id),
        "user_id": user_id,
    })
    if not session:
        raise HTTPException(status_code=404, detail="Chat not found.")
    return session


@router.get("/{document_id}/sessions")
async def list_sessions(document_id: str, current_user: dict = Depends(get_current_user)):
    _valid_id(document_id)
    cursor = chat_sessions_collection.find(
        {"user_id": str(current_user["_id"]), "document_id": document_id},
        {"messages": 0},
    ).sort("updated_at", -1)

    sessions = [
        {
            "id": str(item["_id"]),
            "document_id": item["document_id"],
            "title": item.get("title") or "New chat",
            "updated_at": item["updated_at"],
        }
        async for item in cursor
    ]
    return {"sessions": sessions}


@router.post("/{document_id}/sessions")
async def create_session(document_id: str, current_user: dict = Depends(get_current_user)):
    object_id = _valid_id(document_id)
    user_id = str(current_user["_id"])

    document = await documents_collection.find_one(
        {"_id": object_id, "user_id": user_id}, {"_id": 1}
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    now = datetime.now(timezone.utc)
    result = await chat_sessions_collection.insert_one({
        "user_id": user_id,
        "document_id": document_id,
        "title": "",
        "messages": [],
        "created_at": now,
        "updated_at": now,
    })

    return {
        "id": str(result.inserted_id),
        "document_id": document_id,
        "title": "New chat",
        "updated_at": now,
    }


@router.get("/session/{session_id}")
async def get_session(session_id: str, current_user: dict = Depends(get_current_user)):
    session = await _owned_session(session_id, str(current_user["_id"]))
    return {
        "id": str(session["_id"]),
        "document_id": session["document_id"],
        "title": session.get("title") or "New chat",
        "messages": [
            {"role": message["role"], "content": message["content"]}
            for message in session.get("messages", [])
        ],
    }


@router.post("/session/{session_id}/messages")
async def ask_in_session(
    session_id: str,
    body: QuestionIn,
    current_user: dict = Depends(get_current_user),
):
    user_id = str(current_user["_id"])
    session = await _owned_session(session_id, user_id)

    document = await documents_collection.find_one({
        "_id": _valid_id(session["document_id"]),
        "user_id": user_id,
    })
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    history = session.get("messages", [])[-MAX_HISTORY_MESSAGES:]

    # The Gemini call is blocking; run it off the event loop
    answer = await run_in_threadpool(ask_question, document["text"], question, history)

    now = datetime.now(timezone.utc)
    await chat_sessions_collection.update_one(
        {"_id": session["_id"]},
        {
            "$push": {
                "messages": {
                    "$each": [
                        {"role": "user", "content": question, "created_at": now},
                        {"role": "ai", "content": answer, "created_at": now},
                    ]
                }
            },
            "$set": {
                "title": session.get("title") or question[:TITLE_LENGTH],
                "updated_at": now,
            },
        },
    )

    return {"answer": answer}


@router.delete("/session/{session_id}")
async def delete_session(session_id: str, current_user: dict = Depends(get_current_user)):
    result = await chat_sessions_collection.delete_one({
        "_id": _valid_id(session_id),
        "user_id": str(current_user["_id"]),
    })
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Chat not found.")
    return {"message": "Chat deleted."}