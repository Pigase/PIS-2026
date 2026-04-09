"""Value Object: Процент прогресса"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProgressPercentage:
    """Value Object: Процент выполнения дорожной карты"""
    
    value: float  # 0.0 to 100.0
    
    def __post_init__(self):
        """Валидация при создании"""
        if not (0 <= self.value <= 100):
            raise ValueError(f"Progress percentage must be between 0 and 100, got {self.value}")
    
    def to_int(self) -> int:
        """Вернуть как целое число"""
        return int(self.value)
    
    def to_float(self) -> float:
        """Вернуть как число с плавающей точкой"""
        return self.value
    
    def as_percent_string(self) -> str:
        """Вернуть как строку с процентом"""
        return f"{self.value:.1f}%"
    
    def is_complete(self) -> bool:
        """Проверить, завершён ли прогресс"""
        return self.value == 100.0
    
    def is_started(self) -> bool:
        """Проверить, начат ли прогресс"""
        return self.value > 0