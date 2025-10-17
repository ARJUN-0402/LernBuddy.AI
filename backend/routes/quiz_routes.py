from fastapi import APIRouter, HTTPException, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime
import random

from models.quiz_model import (
    QuizCreate, QuizResponse, QuizAttempt, QuizResult, Question,
    VocabularyItem, VocabularySet
)
from ai.quiz_generator import quiz_generator
from database.connect import get_database
from .auth_routes import get_current_user

router = APIRouter()

@router.post("/generate", response_model=QuizResponse)
async def generate_quiz(
    quiz_request: QuizCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Generate a new quiz"""
    try:
        # Generate quiz using AI
        quiz = quiz_generator.create_quiz(
            title=quiz_request.title,
            difficulty=quiz_request.difficulty,
            category=quiz_request.category,
            num_questions=len(quiz_request.questions) if quiz_request.questions else 8,
            description=quiz_request.description
        )

        # Convert to QuizInDB format
        quiz_dict = quiz.dict()
        quiz_dict.update({
            "created_by": current_user["username"],
            "created_at": datetime.utcnow(),
            "is_active": True,
            "total_questions": len(quiz.questions),
            "total_points": sum(q.points for q in quiz.questions)
        })

        # Save quiz to database
        result = await db.quizzes.insert_one(quiz_dict)

        # Convert ObjectId to string for response
        quiz_dict["id"] = str(result.inserted_id)

        return QuizResponse(**quiz_dict)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating quiz: {str(e)}"
        )

@router.get("/available", response_model=List[QuizResponse])
async def get_available_quizzes(
    difficulty: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 20,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get available quizzes"""
    try:
        # Build query
        query: dict = {"is_active": True}
        if difficulty:
            query["difficulty"] = difficulty
        if category:
            query["category"] = category

        # Get quizzes
        quizzes = await db.quizzes.find(query).limit(limit).to_list(None)

        # Convert ObjectId to string for JSON serialization
        for quiz in quizzes:
            quiz["id"] = str(quiz["_id"])
            del quiz["_id"]

        return [QuizResponse(**quiz) for quiz in quizzes]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving quizzes: {str(e)}"
        )

@router.get("/{quiz_id}", response_model=QuizResponse)
async def get_quiz(
    quiz_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get a specific quiz by ID"""
    try:
        quiz = await db.quizzes.find_one({"_id": quiz_id, "is_active": True})
        if not quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )

        # Convert ObjectId to string for response
        quiz["id"] = str(quiz["_id"])
        del quiz["_id"]

        return QuizResponse(**quiz)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving quiz: {str(e)}"
        )

@router.post("/{quiz_id}/attempt", response_model=dict)
async def start_quiz_attempt(
    quiz_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Start a quiz attempt"""
    try:
        # Get quiz
        quiz = await db.quizzes.find_one({"_id": quiz_id, "is_active": True})
        if not quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )

        # Create attempt record
        attempt = QuizAttempt(
            quiz_id=quiz_id,
            user_id=current_user["username"],
            started_at=datetime.utcnow()
        )

        result = await db.quiz_attempts.insert_one(attempt.dict())

        return {
            "attempt_id": str(result.inserted_id),
            "quiz_id": quiz_id,
            "questions": quiz["questions"],
            "time_limit": quiz.get("time_limit")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error starting quiz: {str(e)}"
        )

@router.post("/{quiz_id}/submit")
async def submit_quiz(
    quiz_id: str,
    answers: dict,  # question_id -> selected_option
    attempt_id: str,
    time_taken: Optional[int] = None,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Submit quiz answers"""
    try:
        # Get quiz
        quiz = await db.quizzes.find_one({"_id": quiz_id})
        if not quiz:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found"
            )

        # Get attempt
        attempt = await db.quiz_attempts.find_one({"_id": attempt_id})
        if not attempt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz attempt not found"
            )

        # Calculate score
        questions = quiz["questions"]
        correct_answers = 0
        total_questions = len(questions)
        question_results = []

        for question in questions:
            q_id = question["id"]
            user_answer = answers.get(q_id)
            correct_answer = question["correct_answer"]
            is_correct = user_answer == correct_answer

            if is_correct:
                correct_answers += 1

            question_results.append({
                "question_id": q_id,
                "question": question["question"],
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct,
                "explanation": question.get("explanation")
            })

        # Calculate percentage and XP
        percentage = (correct_answers / total_questions) * 100
        passed = percentage >= quiz.get("passing_score", 70)
        xp_earned = int(correct_answers * 10 * (2 if passed else 1))

        # Update attempt
        await db.quiz_attempts.update_one(
            {"_id": attempt_id},
            {
                "$set": {
                    "answers": answers,
                    "score": correct_answers,
                    "percentage": percentage,
                    "passed": passed,
                    "completed_at": datetime.utcnow(),
                    "time_taken": time_taken,
                    "xp_earned": xp_earned
                }
            }
        )

        # Update user XP and stats
        await db.users.update_one(
            {"username": current_user["username"]},
            {
                "$inc": {"xp": xp_earned, "total_xp": xp_earned},
                "$set": {"last_active": datetime.utcnow()}
            }
        )

        # Add to completed lessons if passed
        if passed:
            lesson_id = f"quiz_{quiz_id}"
            await db.users.update_one(
                {"username": current_user["username"]},
                {
                    "$addToSet": {"completed_lessons": lesson_id},
                    "$set": {"last_active": datetime.utcnow()}
                }
            )

        return QuizResult(
            quiz_id=quiz_id,
            quiz_title=quiz["title"],
            user_id=current_user["username"],
            score=correct_answers,
            percentage=percentage,
            passed=passed,
            total_questions=total_questions,
            correct_answers=correct_answers,
            time_taken=time_taken or 0,
            xp_earned=xp_earned,
            completed_at=datetime.utcnow(),
            question_results=question_results
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error submitting quiz: {str(e)}"
        )

@router.get("/user/history")
async def get_user_quiz_history(
    limit: int = 10,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Get user's quiz history"""
    try:
        attempts = await db.quiz_attempts.find(
            {"user_id": current_user["username"]}
        ).sort("started_at", -1).limit(limit).to_list(None)

        # Convert ObjectId to string and add quiz details
        for attempt in attempts:
            attempt["id"] = str(attempt["_id"])
            del attempt["_id"]

            # Get quiz title
            quiz = await db.quizzes.find_one({"_id": attempt["quiz_id"]})
            if quiz:
                attempt["quiz_title"] = quiz["title"]

        return {"attempts": attempts}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving history: {str(e)}"
        )