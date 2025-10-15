from pydantic import BaseModel
from typing import List, Optional

class Project(BaseModel):
    title: str
    description: str
    technologies: List[str]
    link: Optional[str] = None
    role: Optional[str] = None
    achievements: Optional[List[str]] = None

class Education(BaseModel):
    institute: str
    degree: str
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    grade: Optional[str] = None

class StudentData(BaseModel):
    full_name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None         # short bio
    target_roles: List[str]              # e.g. ["ML Intern", "Data Scientist"]
    skills: List[str]
    tools: List[str]
    projects: List[Project]
    education: List[Education]
    linkedin: Optional[str] = None
    github: Optional[str] = None
    extra: Optional[str] = None
