from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


@dataclass
class StepDto:
    """DTO для шага (чтение)"""
    step_id: str
    title: str
    description: str
    order: int
    required_pr: bool
    estimated_hours: int


@dataclass
class RoadmapDto:
    """DTO для дорожной карты (чтение)"""
    roadmap_id: str
    title: str
    description: str
    difficulty_level: str
    author_id: str
    status: str
    steps: List[StepDto]
    step_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None