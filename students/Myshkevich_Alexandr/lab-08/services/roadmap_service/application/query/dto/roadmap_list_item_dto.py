from dataclasses import dataclass
from datetime import datetime


@dataclass
class RoadmapListItemDto:
    """DTO для элемента списка дорожных карт"""
    roadmap_id: str
    title: str
    description: str
    difficulty_level: str
    author_id: str
    step_count: int
    status: str
    created_at: datetime