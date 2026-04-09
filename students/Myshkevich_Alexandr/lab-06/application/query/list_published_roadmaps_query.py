from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ListPublishedRoadmapsQuery:
    """Запрос на получение списка опубликованных дорожных карт"""
    limit: int = 50
    offset: int = 0
    difficulty_level: Optional[str] = None  # beginner, junior, middle, senior

    def __post_init__(self):
        if self.limit < 1 or self.limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        if self.offset < 0:
            raise ValueError("Offset cannot be negative")
        if self.difficulty_level and self.difficulty_level not in ["beginner", "junior", "middle", "senior"]:
            raise ValueError(f"Invalid difficulty level: {self.difficulty_level}")