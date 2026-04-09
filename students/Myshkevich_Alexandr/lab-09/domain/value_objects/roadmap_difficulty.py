"""Value Object: Сложность дорожной карты"""

from dataclasses import dataclass
from enum import Enum


class DifficultyLevel(Enum):
    """Уровни сложности"""
    BEGINNER = "beginner"      # для новичков
    JUNIOR = "junior"          # для джунов
    MIDDLE = "middle"          # для мидлов
    SENIOR = "senior"          # для сеньоров


@dataclass(frozen=True)
class RoadmapDifficulty:
    """Value Object: Уровень сложности дорожной карты"""
    
    level: DifficultyLevel
    estimated_weeks: int  # estimated weeks to complete
    min_hours_per_week: int = 5  # минимальная нагрузка в неделю
    
    def __post_init__(self):
        """Валидация при создании"""
        if not isinstance(self.level, DifficultyLevel):
            raise ValueError(f"Invalid difficulty level: {self.level}")
        
        if self.estimated_weeks <= 0:
            raise ValueError(f"Estimated weeks must be positive, got {self.estimated_weeks}")
        
        if self.min_hours_per_week <= 0:
            raise ValueError(f"Min hours per week must be positive, got {self.min_hours_per_week}")
    
    def total_hours(self) -> int:
        """Рассчитать общее количество часов"""
        return self.estimated_weeks * self.min_hours_per_week
    
    def is_beginner_friendly(self) -> bool:
        """Проверить, подходит ли для новичков"""
        return self.level == DifficultyLevel.BEGINNER
    
    def as_string(self) -> str:
        """Вернуть уровень сложности как строку"""
        return self.level.value