"""
UserProgressView: Read Model (Проекция)

Денормализованная модель для быстрого чтения прогресса пользователя
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict


@dataclass
class UserProgressView:
    """
    Read Model: Денормализованная проекция прогресса пользователя
    
    Отличия от Write Model (UserProgress):
    - Данные дорожной карты денормализованы
    - Предвычислен процент выполнения
    - Нет бизнес-логики (только данные)
    """
    
    user_id: str
    roadmap_id: str
    
    # Данные дорожной карты (денормализовано)
    roadmap_title: str
    roadmap_status: str
    total_steps: int
    
    # Данные прогресса
    completed_step_ids: List[str]
    completed_count: int
    percentage: float
    
    # Данные PR ссылок
    pr_links: Dict[str, str]
    
    # Временные метки
    started_at: datetime
    completed_at: Optional[datetime] = None
    last_activity_at: Optional[datetime] = None
    
    # Флаг завершения
    is_completed: bool
    
    def __post_init__(self):
        self.is_completed = self.completed_count == self.total_steps if self.total_steps > 0 else False


# SQL скрипт для создания таблицы user_progress_views

CREATE_USER_PROGRESS_VIEWS_TABLE = """
CREATE TABLE IF NOT EXISTS user_progress_views (
    user_id VARCHAR(100) NOT NULL,
    roadmap_id VARCHAR(50) NOT NULL,
    roadmap_title VARCHAR(255) NOT NULL,
    roadmap_status VARCHAR(20) NOT NULL,
    total_steps INTEGER NOT NULL,
    completed_step_ids JSON DEFAULT '[]',
    completed_count INTEGER NOT NULL DEFAULT 0,
    percentage FLOAT NOT NULL DEFAULT 0.0,
    pr_links JSON DEFAULT '{}',
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    last_activity_at TIMESTAMP,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (user_id, roadmap_id)
);

-- Индексы для оптимизации запросов
CREATE INDEX IF NOT EXISTS idx_user_progress_user_completed ON user_progress_views(user_id, is_completed);
CREATE INDEX IF NOT EXISTS idx_user_progress_roadmap_percentage ON user_progress_views(roadmap_id, percentage);
CREATE INDEX IF NOT EXISTS idx_user_progress_started_at ON user_progress_views(started_at);
CREATE INDEX IF NOT EXISTS idx_user_progress_is_completed ON user_progress_views(is_completed);
"""