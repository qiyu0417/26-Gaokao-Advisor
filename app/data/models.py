"""Data models for Gaokao advisor."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class ScoreSegment:
    """One row from 一分一段表."""
    year: int
    category: str
    score: int
    rank: int
    segment_count: int


@dataclass(frozen=True)
class BatchLine:
    """批次分数线 for one year/category."""
    year: int
    category: str
    batch: str
    score: int


@dataclass(frozen=True)
class School:
    """院校信息."""
    id: int
    name: str
    city: str
    province: str
    level: str
    school_type: str
    website: str = ''


@dataclass(frozen=True)
class Major:
    """专业信息."""
    id: int
    name: str
    category: str
    degree_years: int = 4
    degree_binding: int = 5
    degree_binding_note: str = ''
    description: str = ''
    ai_replace_risk: int = 3
    avg_salary: Optional[int] = None


@dataclass(frozen=True)
class SchoolAdmission:
    """院校投档线."""
    id: Optional[int] = None
    year: int = 0
    school_id: int = 0
    school_name: str = ''
    category: str = ''
    batch: str = ''
    min_score: int = 0
    min_rank: int = 0


@dataclass(frozen=True)
class SchoolMajor:
    """院校-专业 招生数据."""
    school_id: int
    major_id: int
    year: int
    min_score: int
    min_rank: int
    enrollment_count: int = 0


@dataclass(frozen=True)
class StudentProfile:
    """考生画像."""
    score: int
    rank: int
    category: str
    city: str = '河南'
    family_income: str = '中等'
    preferred_cities: tuple[str, ...] = ()
    preferred_majors: tuple[str, ...] = ()
    preferred_levels: tuple[str, ...] = ()
    career_goal: str = ''
    hobbies: tuple[str, ...] = ()
