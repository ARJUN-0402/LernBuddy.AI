from fastapi import APIRouter, HTTPException, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime, timedelta

from models.user_model import (
    UserResponse, UserUpdate, UserStats, LeaderboardEntry,
    LessonProgress
)
from database.connect import get_database
from .auth_routes import get_current_user

router = APIRouter()

@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user's profile"""
    # Convert ObjectId to string for JSON serialization
    current_user["id"] = str(current_user["_id"])
    del current_user["_id"]
    del current_user["hashed_password"]

    return UserResponse(**current_user)

@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_update: UserUpdate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    try:
        # Update user data
        update_data = {k: v for k, v in user_update.dict().items() if v is not None}

        if update_data:
            await db.users.update_one(
                {"username": current_user["username"]},
                {"$set": update_data}
            )

        # Get updated user
        updated_user = await db.users.find_one({"username": current_user["username"]})

        # Convert ObjectId to string for response
        updated_user["id"] = str(updated_user["_id"])
        del updated_user["_id"]
        del updated_user["hashed_password"]

        return UserResponse(**updated_user)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating profile: {str(e)}"
        )

@router.get("/stats", response_model=UserStats)
async def get_user_stats(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Get detailed user statistics"""
    try:
        # Get user's quiz attempts
        quiz_attempts = await db.quiz_attempts.find(
            {"user_id": current_user["username"]}
        ).to_list(None)

        # Get grammar attempts
        grammar_attempts = await db.grammar_attempts.find(
            {"user_id": current_user["username"]}
        ).to_list(None)

        # Calculate statistics
        total_quiz_attempts = len(quiz_attempts)
        passed_quizzes = len([a for a in quiz_attempts if a.get("passed", False)])
        quiz_pass_rate = (passed_quizzes / total_quiz_attempts * 100) if total_quiz_attempts > 0 else 0

        # Calculate average accuracy for grammar
        grammar_accuracy = 0
        if grammar_attempts:
            grammar_accuracy = sum(a.get("accuracy_score", 0) for a in grammar_attempts) / len(grammar_attempts)

        # Calculate current streak (consecutive days with activity)
        current_streak = await calculate_streak(current_user["username"], db)

        # Calculate longest streak
        longest_streak = await calculate_longest_streak(current_user["username"], db)

        # Calculate weekly XP (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_xp = await db.users.aggregate([
            {"$match": {"username": current_user["username"]}},
            {"$project": {"total_xp": 1}}
        ]).to_list(1)

        weekly_xp = [current_user.get("total_xp", 0)]  # Simplified for now

        # Study time (estimated based on attempts)
        estimated_study_time = (total_quiz_attempts * 10) + (len(grammar_attempts) * 2)  # minutes

        return UserStats(
            total_xp=current_user.get("total_xp", 0),
            current_level=current_user.get("level", "A1"),
            lessons_completed=len(current_user.get("completed_lessons", [])),
            current_streak=current_streak,
            longest_streak=longest_streak,
            accuracy_rate=round((quiz_pass_rate + grammar_accuracy) / 2, 1),
            study_time_minutes=estimated_study_time,
            weekly_xp=weekly_xp
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving stats: {str(e)}"
        )

@router.get("/leaderboard", response_model=List[LeaderboardEntry])
async def get_leaderboard(
    limit: int = 10,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get top users by XP"""
    try:
        # Get top users by total XP
        top_users = await db.users.find(
            {"is_active": True}
        ).sort("total_xp", -1).limit(limit).to_list(None)

        leaderboard = []
        for i, user in enumerate(top_users, 1):
            leaderboard.append(LeaderboardEntry(
                username=user["username"],
                level=user.get("level", "A1"),
                xp=user.get("total_xp", 0),
                avatar_url=user.get("avatar_url"),
                rank=i
            ))

        return leaderboard

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving leaderboard: {str(e)}"
        )

@router.get("/achievements")
async def get_user_achievements(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    """Get user's achievements and badges"""
    try:
        # Get user's current stats
        user = current_user
        badges = user.get("badges", [])

        # Define available badges
        available_badges = {
            "first_quiz": {
                "name": "Quiz Debutant",
                "description": "Complete your first quiz",
                "icon": "🎯",
                "earned": len(user.get("completed_lessons", [])) > 0
            },
            "grammar_guru": {
                "name": "Grammar Guru",
                "description": "Use grammar correction 10 times",
                "icon": "📝",
                "earned": False  # Would check grammar attempts count
            },
            "streak_master": {
                "name": "Streak Master",
                "description": "Maintain a 7-day learning streak",
                "icon": "🔥",
                "earned": user.get("streak", 0) >= 7
            },
            "xp_collector": {
                "name": "XP Collector",
                "description": "Earn 1000 total XP",
                "icon": "⭐",
                "earned": user.get("total_xp", 0) >= 1000
            },
            "level_up": {
                "name": "Level Up!",
                "description": "Reach level A2",
                "icon": "⬆️",
                "earned": user.get("level", "A1") != "A1"
            }
        }

        # Update earned badges
        for badge_id, badge_info in available_badges.items():
            if badge_info["earned"] and badge_id not in badges:
                badges.append(badge_id)

        # Update user badges if new ones were earned
        if len(badges) > len(user.get("badges", [])):
            await db.users.update_one(
                {"username": user["username"]},
                {"$set": {"badges": badges}}
            )

        # Return badge information
        return {
            "earned_badges": [available_badges[badge] for badge in badges if badge in available_badges],
            "available_badges": available_badges,
            "total_badges": len([b for b in available_badges.values() if b["earned"]])
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving achievements: {str(e)}"
        )

async def calculate_streak(username: str, db: AsyncIOMotorDatabase) -> int:
    """Calculate current learning streak"""
    try:
        # Get recent activity (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)

        # Get quiz attempts in the last 30 days
        quiz_attempts = await db.quiz_attempts.find({
            "user_id": username,
            "completed_at": {"$gte": thirty_days_ago}
        }).sort("completed_at", -1).to_list(None)

        # Get grammar attempts in the last 30 days
        grammar_attempts = await db.grammar_attempts.find({
            "user_id": username,
            "created_at": {"$gte": thirty_days_ago}
        }).sort("created_at", -1).to_list(None)

        # Combine and sort all activities
        all_activities = []
        for attempt in quiz_attempts:
            all_activities.append(attempt.get("completed_at", attempt.get("started_at")))
        for attempt in grammar_attempts:
            all_activities.append(attempt.get("created_at"))

        if not all_activities:
            return 0

        # Sort activities by date
        all_activities.sort(reverse=True)

        # Calculate streak
        streak = 0
        current_date = datetime.utcnow().date()

        for activity_date in [a.date() for a in all_activities]:
            if activity_date == current_date - timedelta(days=streak):
                streak += 1
            else:
                break

        return streak

    except Exception as e:
        print(f"Error calculating streak: {e}")
        return 0

async def calculate_longest_streak(username: str, db: AsyncIOMotorDatabase) -> int:
    """Calculate longest learning streak"""
    try:
        # Get all activities
        quiz_attempts = await db.quiz_attempts.find({
            "user_id": username
        }).sort("completed_at", 1).to_list(None)

        grammar_attempts = await db.grammar_attempts.find({
            "user_id": username
        }).sort("created_at", 1).to_list(None)

        # Combine activities
        all_activities = []
        for attempt in quiz_attempts:
            all_activities.append(attempt.get("completed_at", attempt.get("started_at")))
        for attempt in grammar_attempts:
            all_activities.append(attempt.get("created_at"))

        if len(all_activities) < 2:
            return len(all_activities)

        # Sort activities
        all_activities.sort()

        # Calculate longest streak
        longest_streak = 1
        current_streak = 1

        for i in range(1, len(all_activities)):
            prev_date = all_activities[i-1].date()
            curr_date = all_activities[i].date()

            if curr_date == prev_date + timedelta(days=1):
                current_streak += 1
                longest_streak = max(longest_streak, current_streak)
            elif curr_date != prev_date:
                current_streak = 1

        return longest_streak

    except Exception as e:
        print(f"Error calculating longest streak: {e}")
        return 0