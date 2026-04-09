"""Тест реального подключения к PostgreSQL"""

from infrastructure.config.database import db
from infrastructure.adapter.out.postgres_roadmap_repository import PostgresRoadmapRepository
from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
import uuid

# Подключаемся к БД
db.connect()
repo = PostgresRoadmapRepository()

# Создаём тестовую карту
difficulty = RoadmapDifficulty(
    level=DifficultyLevel.BEGINNER,
    estimated_weeks=4,
    min_hours_per_week=5
)

roadmap = Roadmap(
    roadmap_id=f"RM-{uuid.uuid4().hex[:8].upper()}",
    title="Тестовая карта",
    description="Создано из Python скрипта",
    difficulty=difficulty,
    author_id="TEST-AUTHOR"
)

# Добавляем шаги
step1 = Step(
    step_id=f"ST-{uuid.uuid4().hex[:6].upper()}",
    title="Шаг 1",
    description="Первый шаг",
    order=1
)
step2 = Step(
    step_id=f"ST-{uuid.uuid4().hex[:6].upper()}",
    title="Шаг 2",
    description="Второй шаг",
    order=2
)

roadmap.add_step(step1)
roadmap.add_step(step2)

# Сохраняем в БД
repo.save(roadmap)
print(f"Сохранена карта: {roadmap.id}")
print(f"  Название: {roadmap.title}")
print(f"  Шагов: {len(roadmap.steps)}")

# Проверяем, что можно прочитать
found = repo.find_by_id(roadmap.id)
print(f"\nПрочитано из БД: {found.id} - {found.title}")

# Закрываем соединение
db.close()
print("\nГотово! Проверь в pgAdmin: SELECT * FROM roadmaps;")