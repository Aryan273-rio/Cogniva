import json
from datetime import datetime, timezone

from bson import ObjectId
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from database import (
    documents_collection,
    quizzes_collection,
    quiz_attempts_collection
)
from services.quiz_service import generate_quiz
from services.topic_stats import weak_topic_names
from dependencies import get_current_user

router = APIRouter()


class QuizSubmission(BaseModel):
    answers: list[str]


def _check_id(value: str):
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid id.")


@router.post("/generate/{document_id}")
async def generate(document_id: str, current_user=Depends(get_current_user)):
    _check_id(document_id)

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "user_id": str(current_user["_id"])
    })

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        questions = await run_in_threadpool(generate_quiz, document["text"])
    except (json.JSONDecodeError, Exception):
        raise HTTPException(status_code=502, detail="Could not generate a valid quiz. Try again.")

    result = await quizzes_collection.insert_one({
        "user_id": str(current_user["_id"]),
        "document_id": document_id,
        "questions": questions,
        "created_at": datetime.now(timezone.utc)
    })

    return {"quiz_id": str(result.inserted_id), "questions": questions}


@router.get("/{quiz_id}")
async def get_quiz(quiz_id: str, current_user=Depends(get_current_user)):
    _check_id(quiz_id)

    quiz = await quizzes_collection.find_one({
        "_id": ObjectId(quiz_id),
        "user_id": str(current_user["_id"])
    })

    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found.")

    return {"quiz_id": str(quiz["_id"]), "questions": quiz["questions"]}


@router.post("/submit/{quiz_id}")
async def submit_quiz(
    quiz_id: str,
    submission: QuizSubmission,
    current_user=Depends(get_current_user)
):
    _check_id(quiz_id)

    quiz = await quizzes_collection.find_one({
        "_id": ObjectId(quiz_id),
        "user_id": str(current_user["_id"])
    })

    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found.")

    questions = quiz["questions"]
    answers = submission.answers

    # Previously a short answer list raised IndexError (500)
    if len(answers) != len(questions):
        raise HTTPException(
            status_code=422,
            detail=f"Expected {len(questions)} answers, got {len(answers)}."
        )

    score = 0
    results = []

    for question, student_answer in zip(questions, answers):
        correct_answer = question["answer"]
        is_correct = student_answer == correct_answer
        if is_correct:
            score += 1

        results.append({
            "question": question["question"],
            "correct_answer": correct_answer,
            "student_answer": student_answer,
            "topic": question.get("topic") or "General",
            "is_correct": is_correct
        })

    percentage = round((score / len(questions)) * 100, 2)

    await quiz_attempts_collection.insert_one({
        "user_id": str(current_user["_id"]),
        "quiz_id": quiz_id,
        "document_id": quiz["document_id"],
        "score": score,
        "total": len(questions),
        "percentage": percentage,
        "results": results,
        "submitted_at": datetime.now(timezone.utc)
    })

    return {
        "score": score,
        "total": len(questions),
        "percentage": percentage,
        "results": results
    }


@router.get("/history/{document_id}")
async def quiz_history(document_id: str, current_user: dict = Depends(get_current_user)):
    _check_id(document_id)
    cursor = quiz_attempts_collection.find({
        "user_id": str(current_user["_id"]),
        "document_id": document_id,
    }).sort("submitted_at", -1)

    attempts = [
        {
            "attempt_id": str(item["_id"]),
            "quiz_id": item["quiz_id"],
            "score": item["score"],
            "total": item["total"],
            "percentage": item["percentage"],
            "submitted_at": item["submitted_at"],
            "results": item["results"],
        }
        async for item in cursor
    ]
    return {"attempts": attempts}


class PracticeRequest(BaseModel):
    topic: str | None = None


@router.post("/practice/{document_id}")
async def practise_weak_topics(
    document_id: str,
    body: PracticeRequest = PracticeRequest(),
    current_user=Depends(get_current_user),
):
    _check_id(document_id)
    user_id = str(current_user["_id"])

    document = await documents_collection.find_one({
        "_id": ObjectId(document_id),
        "user_id": user_id,
    })
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    if body.topic and body.topic.strip():
        focus = [body.topic.strip()[:60]]
    else:
        attempts = await quiz_attempts_collection.find({
            "user_id": user_id,
            "document_id": document_id,
        }).to_list(length=500)
        focus = weak_topic_names(attempts)[:5]
        if not focus:
            raise HTTPException(
                status_code=400,
                detail="No weak topics yet. Take a quiz first, then practise your weak topics.",
            )

    questions = await run_in_threadpool(generate_quiz, document["text"], focus)

    result = await quizzes_collection.insert_one({
        "user_id": user_id,
        "document_id": document_id,
        "questions": questions,
        "focus_topics": focus,
        "created_at": datetime.now(timezone.utc),
    })

    return {
        "quiz_id": str(result.inserted_id),
        "questions": questions,
        "focus_topics": focus,
    }