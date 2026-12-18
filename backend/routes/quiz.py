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
