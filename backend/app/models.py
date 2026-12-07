
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey,
    Enum, Float, DateTime
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum

from .database import Base


# --------------------------------------------------
# 1. ENUMS
# --------------------------------------------------

class UserRole(str, enum.Enum):
    student = "student"
    counselor = "counselor"
    admin = "admin"


class OutlookType(str, enum.Enum):
    declining = "declining"
    stable = "stable"
    growing = "growing"
    rapid_growth = "rapid_growth"


# --------------------------------------------------
# 2. USER MODEL
# --------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    role = Column(
        Enum(UserRole),
        default=UserRole.student,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    responses = relationship(
        "AssessmentResponse",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    assessment_attempts = relationship(
        "AssessmentAttempt",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    recommendations = relationship(
        "Recommendation",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# --------------------------------------------------
# 3. CAREER MODEL
# --------------------------------------------------

class Career(Base):
    __tablename__ = "careers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)

    qualifications = Column(Text)
    required_skills = Column(String(255))
    salary_range = Column(String(100))
    education_level = Column(String(100))
    outlook = Column(Enum(OutlookType))
    possible_pathways = Column(Text)
    category = Column(String(50))

    recommended_to = relationship(
        "Recommendation",
        back_populates="career"
    )


# --------------------------------------------------
# 4. ASSESSMENT QUESTION MODEL
# --------------------------------------------------

class AssessmentQuestion(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)

    question_code = Column(
        String(3),
        unique=True,
        nullable=True,
        index=True
    )

    question_text = Column(String(255), nullable=False)
    category = Column(String(50))

    answers = relationship(
        "AssessmentResponse",
        back_populates="question",
        cascade="all, delete-orphan"
    )


# --------------------------------------------------
# 5. ASSESSMENT ATTEMPT MODEL
# --------------------------------------------------

class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    started_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    status = Column(
        String(20),
        default="in_progress",
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="assessment_attempts"
    )

    responses = relationship(
        "AssessmentResponse",
        back_populates="attempt",
        cascade="all, delete-orphan"
    )


# --------------------------------------------------
# 6. ASSESSMENT RESPONSE MODEL
# --------------------------------------------------

class AssessmentResponse(Base):
    __tablename__ = "assessment_responses"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    question_id = Column(
        Integer,
        ForeignKey("assessments.id"),
        nullable=False
    )

    attempt_id = Column(
        Integer,
        ForeignKey("assessment_attempts.id"),
        nullable=True,
        index=True
    )

    score = Column(Integer, nullable=False)

    user = relationship(
        "User",
        back_populates="responses"
    )

    question = relationship(
        "AssessmentQuestion",
        back_populates="answers"
    )

    attempt = relationship(
        "AssessmentAttempt",
        back_populates="responses"
    )


# --------------------------------------------------
# 7. RECOMMENDATION MODEL
# --------------------------------------------------

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    career_id = Column(
        Integer,
        ForeignKey("careers.id"),
        nullable=False
    )

    match_score = Column(Float)
    ai_reasoning = Column(Text)
    user_rating = Column(Integer, nullable=True)
    feedback_notes = Column(Text, nullable=True)

    user = relationship(
        "User",
        back_populates="recommendations"
    )

    career = relationship(
        "Career",
        back_populates="recommended_to"
    )


# --------------------------------------------------
# 8. EDUCATIONAL RESOURCE MODEL
# --------------------------------------------------

class EducationalResource(Base):
    __tablename__ = "educational_resources"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    content_type = Column(String(50))
    url = Column(String(255), nullable=False)

    added_by_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    added_by = relationship("User")

