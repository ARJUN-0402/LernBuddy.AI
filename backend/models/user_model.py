from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class UserInDB(UserBase):
    id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    level: str = "A1"  # German proficiency level A1-C2
    xp: int = 0
    total_xp: int = 0
    streak: int = 0
    last_active: Optional[datetime] = None
    badges: List[str] = Field(default_factory=list)
    completed_lessons: List[str] = Field(default_factory=list)
    avatar_url: Optional[str] = None

class UserResponse(UserBase):
    id: str
    level: str
    xp: int
    total_xp: int
    streak: int
    badges: List[str]
    completed_lessons: List[str]
    created_at: datetime
    avatar_url: Optional[str] = None

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    avatar_url: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    username: Optional[str] = None

class LeaderboardEntry(BaseModel):
    username: str
    level: str
    xp: int
    avatar_url: Optional[str] = None
    rank: int

# Progress tracking models
class LessonProgress(BaseModel):
    lesson_id: str
    completed: bool = False
    score: Optional[int] = None
    attempts: int = 0
    best_score: Optional[int] = None
    completed_at: Optional[datetime] = None

class UserStats(BaseModel):
    total_xp: int
    current_level: str
    lessons_completed: int
    current_streak: int
    longest_streak: int
    accuracy_rate: float
    study_time_minutes: int
    weekly_xp: List[int]  # XP gained in last 7 days