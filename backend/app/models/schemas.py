"""Pydantic models = the shape (and validation) of every request and response."""
from typing import Literal, Optional
from pydantic import BaseModel, Field

Level = Literal["Beginner", "Intermediate", "Advanced"]


class SkillInput(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    level: Level


class Project(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=400)


class CounsellorRequest(BaseModel):
    """A question for the Career Counsellor Agent plus the student's current situation."""
    message: str = Field(min_length=1, max_length=500)
    target_role: str = "Java Developer"
    skills: list[SkillInput] = []
    interests: list[str] = []
    projects: list[Project] = []
    hours_per_week: int = Field(default=10, ge=2, le=60)
    progress: dict[str, str] = {}      # skill -> Not Started / In Progress / Completed (kept in the browser)
    context: dict = {}                 # what the last answer was about, for follow-up questions


class StudentRequest(BaseModel):
    """What the student agents need to know about the student."""
    target_role: str = Field(min_length=1)
    skills: list[SkillInput] = []
    interests: list[str] = []
    projects: list[Project] = []
    hours_per_week: int = Field(default=10, ge=2, le=60)


class Profile(BaseModel):
    name: str = Field(default="Student", max_length=80)
    college: str = Field(default="", max_length=120)
    degree: str = Field(default="B.Tech", max_length=60)
    branch: str = Field(default="Computer Science", max_length=80)
    graduation_year: int = Field(default=2027, ge=2000, le=2040)
    target_role: str = "Java Developer"
    skills: list[SkillInput] = []
    interests: list[str] = []            # preferred learning areas (skill categories)
    projects: list[Project] = []         # projects / experience
