from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        return field_schema

# User Models
class UserProfile(BaseModel):
    first_name: str
    last_name: str
    avatar_url: Optional[str] = None
    level: str = "Débutant"
    bio: Optional[str] = None

class UserProgress(BaseModel):
    points_total: int = 0
    streak: int = 0
    completed_courses: int = 0
    badges: List[str] = []

class UserPreferences(BaseModel):
    categories: List[str] = []
    notifications: bool = True

class User(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    username: str
    email: EmailStr
    password_hash: str
    role: str = "student"  # student, teacher, admin
    profile: UserProfile
    progress: UserProgress = Field(default_factory=UserProgress)
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: str = "student"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: EmailStr
    role: str
    profile: UserProfile
    progress: UserProgress
    created_at: datetime

# Channel Models
class SocialLinks(BaseModel):
    website: Optional[str] = None
    twitter: Optional[str] = None
    linkedin: Optional[str] = None

class Channel(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    description: str
    avatar_url: str
    owner_id: PyObjectId
    subscribers_count: int = 0
    verified: bool = False
    category: str
    social_links: SocialLinks = Field(default_factory=SocialLinks)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class ChannelCreate(BaseModel):
    name: str
    description: str
    avatar_url: str
    category: str
    social_links: Optional[SocialLinks] = None

class ChannelResponse(BaseModel):
    id: str
    name: str
    description: str
    avatar_url: str
    subscribers_count: int
    verified: bool
    category: str
    social_links: SocialLinks
    created_at: datetime

# Video Models
class QuizQuestion(BaseModel):
    question: str
    options: List[str]
    correct_answer: int

class QuizData(BaseModel):
    questions: List[QuizQuestion] = []

class VideoResource(BaseModel):
    title: str
    type: str  # "pdf", "link", "exercise"
    url: str

class Video(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    title: str
    description: str
    thumbnail_url: str
    video_url: str  # YouTube URL or local file
    duration: str  # "15:32"
    channel_id: PyObjectId
    category: str
    level: str  # "Débutant", "Intermédiaire", "Avancé"
    tags: List[str] = []
    views_count: int = 0
    rating: float = 0.0  # 0.0 to 5.0
    has_quiz: bool = False
    quiz_data: QuizData = Field(default_factory=QuizData)
    resources: List[VideoResource] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class VideoCreate(BaseModel):
    title: str
    description: str
    thumbnail_url: str
    video_url: str
    duration: str
    channel_id: str
    category: str
    level: str
    tags: List[str] = []
    has_quiz: bool = False
    quiz_data: Optional[QuizData] = None
    resources: List[VideoResource] = []

class VideoResponse(BaseModel):
    id: str
    title: str
    description: str
    thumbnail_url: str
    video_url: str
    duration: str
    channel_id: str
    channel_name: str
    channel_avatar: str
    channel_verified: bool
    category: str
    level: str
    tags: List[str]
    views_count: int
    rating: float
    has_quiz: bool
    resources: List[VideoResource]
    created_at: datetime
    progress: int = 0  # Will be populated based on user progress

# User Video Progress Models
class VideoProgress(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    video_id: PyObjectId
    progress_percentage: int = 0  # 0-100
    completed: bool = False
    quiz_score: Optional[int] = None
    quiz_attempts: int = 0
    watch_time: int = 0  # seconds
    last_watched_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class ProgressUpdate(BaseModel):
    progress_percentage: int
    watch_time: Optional[int] = None

class QuizSubmission(BaseModel):
    answers: List[int]

class QuizResult(BaseModel):
    score: int
    total_questions: int
    correct_answers: List[int]
    passed: bool

# Category Models
class Category(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    icon: str
    color: str
    description: str
    video_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class CategoryResponse(BaseModel):
    id: str
    name: str
    icon: str
    color: str
    description: str
    video_count: int

# Search and Filter Models
class SearchQuery(BaseModel):
    q: str
    category: Optional[str] = None
    level: Optional[str] = None
    has_quiz: Optional[bool] = None
    limit: int = 20
    skip: int = 0

class SearchResult(BaseModel):
    videos: List[VideoResponse]
    channels: List[ChannelResponse]
    total_count: int

# Subscription Models
class Subscription(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    channel_id: PyObjectId
    subscribed_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Favorite Models
class Favorite(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    video_id: PyObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}