from fastapi import APIRouter, HTTPException, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional
from datetime import datetime

from models.quiz_model import GrammarCorrectionRequest, GrammarCorrectionResponse, GrammarAttempt
from ai.grammar_correction import grammar_corrector
from database.connect import get_database
from .auth_routes import get_current_user

router = APIRouter()

@router.post("/correct", response_model=GrammarCorrectionResponse)
async def correct_grammar(
    request: GrammarCorrectionRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Correct German grammar in the provided text"""
    try:
        result = await grammar_corrector.correct_text(request.text, current_user.get("username"))

        # Save attempt to database if user is logged in
        if current_user:
            attempt = GrammarAttempt(
                user_id=current_user["username"],
                original_text=request.text,
                corrected_text=result["corrected_text"],
                corrections=result["corrections"],
                accuracy_score=result["confidence"]
            )

            await db.grammar_attempts.insert_one(attempt.dict())

            # Update user XP
            xp_earned = max(1, int(result["confidence"] * 10))
            await db.users.update_one(
                {"username": current_user["username"]},
                {
                    "$inc": {"xp": xp_earned, "total_xp": xp_earned},
                    "$set": {"last_active": datetime.utcnow()}
                }
            )

        return GrammarCorrectionResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error correcting grammar: {str(e)}"
        )

@router.get("/history")
async def get_correction_history(
    limit: int = 10,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Get user's grammar correction history"""
    try:
        # Get recent attempts for the current user
        attempts = await db.grammar_attempts.find(
            {"user_id": current_user["username"]}
        ).sort("created_at", -1).limit(limit).to_list(None)

        # Convert ObjectId to string for JSON serialization
        for attempt in attempts:
            attempt["id"] = str(attempt.pop("_id"))

        return {"attempts": attempts}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving history: {str(e)}"
        )

@router.get("/stats")
async def get_grammar_stats(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Get user's grammar correction statistics"""
    try:
        # Get user's attempts
        attempts = await db.grammar_attempts.find(
            {"user_id": current_user["username"]}
        ).to_list(None)

        if not attempts:
            return {
                "total_attempts": 0,
                "average_accuracy": 0.0,
                "improvement_trend": [],
                "common_mistakes": []
            }

        # Calculate statistics
        total_attempts = len(attempts)
        avg_accuracy = sum(attempt.get("accuracy_score", 0) for attempt in attempts) / total_attempts

        # Get recent accuracy scores for trend analysis
        recent_attempts = attempts[-10:]  # Last 10 attempts
        trend = [attempt.get("accuracy_score", 0) for attempt in recent_attempts]

        # Count common correction types
        correction_types = {}
        for attempt in attempts:
            for correction in attempt.get("corrections", []):
                corr_type = correction.get("type", "unknown")
                correction_types[corr_type] = correction_types.get(corr_type, 0) + 1

        common_mistakes = [
            {"type": k, "count": v}
            for k, v in sorted(correction_types.items(), key=lambda x: x[1], reverse=True)[:5]
        ]

        return {
            "total_attempts": total_attempts,
            "average_accuracy": round(avg_accuracy, 2),
            "improvement_trend": trend,
            "common_mistakes": common_mistakes
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving stats: {str(e)}"
        )