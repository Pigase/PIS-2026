"""
RoadmapView: Read Model (Проекция)

Денормализованная модель для быстрого чтения
Предметная область: Roadmaps «Как стать джуном»
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class RoadmapView:
    """
    Read Model: Денормализованная проекция Roadmap
    
    Отличия от Write Model (Roadmap):
    - Все данные денормализованы (шаги включены напрямую)
    - Нет бизнес-логики (только данные)
    - Нет доменных событий
    - Оптимизирована для SELECT
    """
    
    # Основные поля
    roadmap_id: str
    title: str
    description: str
    status: str  # "DRAFT", "PUBLISHED", "ARCHIVED"
    
    # Данные автора (денормализовано)
    author_id: str
    
    # Данные сложности (денормализовано)
    difficulty_level: str  # "beginner", "junior", "middle", "senior"
    estimated_weeks: int
    min_hours_per_week: int
    total_hours: int
    
    # Данные шагов (денормализовано)
    steps_count: int
    steps_with_pr_count: int
    steps_titles: List[str]
    
    # Временные метки
    created_at: datetime
    updated_at: Optional[datetime] = None
    published_at: Optional[datetime] = None
    archived_at: Optional[datetime] = None


# SQL скрипт для создания таблицы roadmap_views

CREATE_ROADMAP_VIEWS_TABLE = """
CREATE TABLE IF NOT EXISTS roadmap_views (
    roadmap_id VARCHAR(50) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description VARCHAR(1000) NOT NULL,
    status VARCHAR(20) NOT NULL,
    author_id VARCHAR(100) NOT NULL,
    difficulty_level VARCHAR(50) NOT NULL,
    estimated_weeks INTEGER NOT NULL,
    min_hours_per_week INTEGER NOT NULL,
    total_hours INTEGER NOT NULL,
    steps_count INTEGER NOT NULL DEFAULT 0,
    steps_with_pr_count INTEGER NOT NULL DEFAULT 0,
    steps_titles JSON DEFAULT '[]',
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP,
    published_at TIMESTAMP,
    archived_at TIMESTAMP
);

-- Индексы для оптимизации запросов
CREATE INDEX IF NOT EXISTS idx_roadmap_views_status ON roadmap_views(status);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_author_id ON roadmap_views(author_id);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_difficulty_level ON roadmap_views(difficulty_level);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_published_at ON roadmap_views(published_at);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_status_published_at ON roadmap_views(status, published_at);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_author_status ON roadmap_views(author_id, status);
CREATE INDEX IF NOT EXISTS idx_roadmap_views_difficulty_status ON roadmap_views(difficulty_level, status);
"""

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

# SQL скрипт для создания материализованного представления

CREATE_MATERIALIZED_VIEW = """
CREATE MATERIALIZED VIEW IF NOT EXISTS roadmaps_summary AS
SELECT 
    rv.roadmap_id,
    rv.title,
    rv.status,
    rv.difficulty_level,
    rv.steps_count,
    COUNT(upv.user_id) as users_started,
    COUNT(CASE WHEN upv.is_completed THEN 1 END) as users_completed,
    AVG(upv.percentage) as avg_completion_rate
FROM roadmap_views rv
LEFT JOIN user_progress_views upv ON rv.roadmap_id = upv.roadmap_id
GROUP BY rv.roadmap_id, rv.title, rv.status, rv.difficulty_level, rv.steps_count;

-- Индекс для материализованного представления
CREATE INDEX IF NOT EXISTS idx_roadmaps_summary_status ON roadmaps_summary(status);
CREATE INDEX IF NOT EXISTS idx_roadmaps_summary_difficulty ON roadmaps_summary(difficulty_level);
"""

# SQL скрипт для обновления материализованного представления

REFRESH_MATERIALIZED_VIEW = "REFRESH MATERIALIZED VIEW CONCURRENTLY roadmaps_summary;"