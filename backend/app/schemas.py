
from pydantic import BaseModel, ConfigDict, Field, EmailStr
from datetime import datetime
from typing import Optional

from .models import UserRole, OutlookType


# --------------------------------------------------
# 1. USER SCHEMAS
# --------------------------------------------------

class UserBase(BaseModel):
    email: EmailStr


# Registration input
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=72)


# Login input
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# User response
class UserResponse(UserBase):
    id: int
    role: UserRole
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# 2. CAREER SCHEMAS
# --------------------------------------------------

class CareerBase(BaseModel):
    title: str
    description: str
    qualifications: Optional[str] = None
    required_skills: Optional[str] = None
    salary_range: Optional[str] = None
    education_level: Optional[str] = None
    outlook: Optional[OutlookType] = None
    possible_pathways: Optional[str] = None
    category: Optional[str] = None


class CareerCreate(CareerBase):
    pass


class CareerResponse(CareerBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# 3. ASSESSMENT QUESTION SCHEMAS
# --------------------------------------------------

class QuestionBase(BaseModel):
    question_text: str
    category: Optional[str] = None


class QuestionCreate(QuestionBase):
    question_code: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=3
    )


class QuestionResponse(QuestionBase):
    id: int
    question_code: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# 4. ASSESSMENT ATTEMPT SCHEMAS
# --------------------------------------------------

class AssessmentAttemptResponse(BaseModel):
    id: int
    user_id: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    status: str

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# 5. ASSESSMENT RESPONSE SCHEMAS
# --------------------------------------------------

class ResponseBase(BaseModel):
    question_id: int
    score: int = Field(ge=1, le=5)


class ResponseCreate(ResponseBase):
    attempt_id: int


class ResponseResponse(ResponseBase):
    id: int
    user_id: int
    attempt_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
