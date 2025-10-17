from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from bson import ObjectId

class Question(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    question: str
    options: List[str]  # Multiple choice options
    correct_answer: str  # The correct option
    explanation: Optional[str] = None  # Explanation for the answer
    difficulty: str = "A1"  # A1, A2, B1, B2
    category: str  # vocabulary, grammar, reading, listening
    points: int = 10

class QuizBase(BaseModel):
    title: str
    description: Optional[str] = None
    difficulty: str = "A1"
    category: str = "mixed"
    time_limit: Optional[int] = None  # in minutes
    passing_score: int = 70  # percentage

class QuizCreate(QuizBase):
    questions: List[Question]

class QuizInDB(QuizBase):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    created_by: str  # user_id
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    questions: List[Question]
    total_questions: int = 0
    total_points: int = 0

class QuizResponse(QuizBase):
    id: str
    created_by: str
    created_at: datetime
    total_questions: int
    total_points: int
    questions: List[Question]

class QuizAttempt(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    quiz_id: str
    user_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    answers: Dict[str, str] = Field(default_factory=dict)  # question_id -> selected_option
    score: Optional[int] = None
    percentage: Optional[float] = None
    passed: Optional[bool] = None
    time_taken: Optional[int] = None  # in seconds
    xp_earned: int = 0

class QuizResult(BaseModel):
    quiz_id: str
    quiz_title: str
    user_id: str
    score: int
    percentage: float
    passed: bool
    total_questions: int
    correct_answers: int
    time_taken: int
    xp_earned: int
    completed_at: datetime
    question_results: List[Dict[str, Any]]  # Detailed results per question

class QuizStats(BaseModel):
    total_attempts: int
    average_score: float
    pass_rate: float
    average_time: int
    most_difficult_questions: List[str]
    common_mistakes: Dict[str, int]  # question_id -> mistake_count

# Grammar correction models
class GrammarCorrectionRequest(BaseModel):
    text: str
    user_id: Optional[str] = None

class GrammarCorrectionResponse(BaseModel):
    original_text: str
    corrected_text: str
    corrections: List[Dict[str, Any]]  # List of corrections made
    explanation: str
    confidence: float
    language: str = "de"

class GrammarAttempt(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    user_id: str
    original_text: str
    corrected_text: str
    corrections: List[Dict[str, Any]]
    accuracy_score: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    lesson_id: Optional[str] = None

# Vocabulary models
class VocabularyItem(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    german: str
    english: str
    pronunciation: Optional[str] = None
    example_sentence: Optional[str] = None
    difficulty: str = "A1"
    category: str
    audio_url: Optional[str] = None

class VocabularySet(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()))
    title: str
    description: str
    difficulty: str
    words: List[VocabularyItem]
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)