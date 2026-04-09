from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class CreateRoadmapCommand:
    """Команда на создание новой дорожной карты"""
    title: str
    description: str
    author_id: str
    difficulty_level: str  # beginner, junior, middle, senior
    steps: List[str]  # список названий шагов

    def __post_init__(self):
        if not self.title or not self.title.strip():
            raise ValueError("Title cannot be empty")
        if not self.description or not self.description.strip():
            raise ValueError("Description cannot be empty")
        if not self.author_id or not self.author_id.strip():
            raise ValueError("Author ID cannot be empty")
        if self.difficulty_level not in ["beginner", "junior", "middle", "senior"]:
            raise ValueError(f"Invalid difficulty level: {self.difficulty_level}")
        if not self.steps or len(self.steps) == 0:
            raise ValueError("Roadmap must have at least one step")