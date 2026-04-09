"""Value Object: Статус шага"""

from dataclasses import dataclass
from enum import Enum


class StepStatusValue(Enum):
    """Допустимые статусы шага"""
    LOCKED = "locked"        # недоступен (предыдущий шаг не выполнен)
    AVAILABLE = "available"   # доступен для выполнения
    COMPLETED = "completed"   # выполнен
    SKIPPED = "skipped"       # пропущен (опционально)


@dataclass(frozen=True)
class StepStatus:
    """Value Object: Статус выполнения шага"""
    
    status: StepStatusValue
    completed_at: str = None  # ISO datetime when completed
    
    def __post_init__(self):
        """Валидация при создании"""
        if not isinstance(self.status, StepStatusValue):
            raise ValueError(f"Invalid status: {self.status}")
        
        if self.status == StepStatusValue.COMPLETED and not self.completed_at:
            raise ValueError("Completed status requires completed_at timestamp")
    
    def is_completed(self) -> bool:
        """Проверить, выполнен ли шаг"""
        return self.status == StepStatusValue.COMPLETED
    
    def is_available(self) -> bool:
        """Проверить, доступен ли шаг"""
        return self.status == StepStatusValue.AVAILABLE
    
    def is_locked(self) -> bool:
        """Проверить, заблокирован ли шаг"""
        return self.status == StepStatusValue.LOCKED