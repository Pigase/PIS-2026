"""
Интеграционные тесты для PostgreSQL репозитория Roadmap

Проверка:
- Сохранение/загрузка дорожных карт из PostgreSQL
- Сохранение/загрузка прогресса пользователя
- Корректность ORM-маппинга
- Работа с реальной БД
"""

import pytest
from datetime import datetime
import uuid

from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.models.user_progress import UserProgress
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from domain.exceptions.domain_exception import DomainException

from infrastructure.adapter.out.postgres_roadmap_repository import PostgresRoadmapRepository
from infrastructure.config.database import db


class TestPostgresRoadmapRepository:
    """Интеграционные тесты репозитория с PostgreSQL"""

    def setup_method(self):
        """Подготовка: очистка таблиц перед каждым тестом"""
        db.connect()
        self.repo = PostgresRoadmapRepository()
        
        # Очищаем таблицы
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmaps")
        
        # Создаём тестовую сложность
        self.difficulty = RoadmapDifficulty(
            level=DifficultyLevel.BEGINNER,
            estimated_weeks=4,
            min_hours_per_week=5
        )

    def teardown_method(self):
        """Очистка после тестов"""
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmaps")
        db.close()

    def test_should_save_new_roadmap(self):
        """Должен сохранить новую дорожную карту"""
        # Arrange
        roadmap = Roadmap(
            roadmap_id="RM-TEST-001",
            title="Тестовая карта",
            description="Описание тестовой карты",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        
        step1 = Step(
            step_id="ST-001",
            title="Шаг 1",
            description="Первый шаг",
            order=1
        )
        step2 = Step(
            step_id="ST-002",
            title="Шаг 2",
            description="Второй шаг",
            order=2
        )
        roadmap.add_step(step1)
        roadmap.add_step(step2)
        
        # Act
        self.repo.save(roadmap)
        
        # Assert
        result = db.execute_query(
            "SELECT id, title, description, author_id, status FROM roadmaps WHERE id = %s",
            ("RM-TEST-001",)
        )
        assert len(result) == 1
        assert result[0]['title'] == "Тестовая карта"
        assert result[0]['author_id'] == "AUTHOR-001"
        assert result[0]['status'] == "DRAFT"
        
        # Проверяем шаги
        steps_result = db.execute_query(
            "SELECT id, title, description, \"order\" FROM steps WHERE roadmap_id = %s ORDER BY \"order\"",
            ("RM-TEST-001",)
        )
        assert len(steps_result) == 2
        assert steps_result[0]['title'] == "Шаг 1"
        assert steps_result[1]['title'] == "Шаг 2"

    def test_should_find_roadmap_by_id(self):
        """Должен найти дорожную карту по ID"""
        # Arrange
        roadmap = Roadmap(
            roadmap_id="RM-TEST-002",
            title="Карта для поиска",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step = Step(
            step_id="ST-010",
            title="Единственный шаг",
            description="Описание шага",
            order=1
        )
        roadmap.add_step(step)
        self.repo.save(roadmap)
        
        # Act
        found = self.repo.find_by_id("RM-TEST-002")
        
        # Assert
        assert found is not None
        assert found.id == "RM-TEST-002"
        assert found.title == "Карта для поиска"
        assert len(found.steps) == 1
        assert found.steps[0].title == "Единственный шаг"

    def test_should_return_none_for_nonexistent_id(self):
        """Должен вернуть None для несуществующего ID"""
        found = self.repo.find_by_id("RM-NOT-EXIST")
        assert found is None

    def test_should_update_existing_roadmap(self):
        """Должен обновить существующую дорожную карту"""
        # Arrange
        roadmap = Roadmap(
            roadmap_id="RM-TEST-003",
            title="Старое название",
            description="Старое описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step = Step(
            step_id="ST-020",
            title="Старый шаг",
            description="Описание",
            order=1
        )
        roadmap.add_step(step)
        self.repo.save(roadmap)
        
        # Изменяем
        roadmap._title = "Новое название"
        roadmap._description = "Новое описание"
        roadmap._status = "PUBLISHED"
        
        # Act
        self.repo.save(roadmap)
        
        # Assert
        result = db.execute_query(
            "SELECT title, description, status FROM roadmaps WHERE id = %s",
            ("RM-TEST-003",)
        )
        assert result[0]['title'] == "Новое название"
        assert result[0]['description'] == "Новое описание"
        assert result[0]['status'] == "PUBLISHED"

    def test_should_find_published_roadmaps(self):
        """Должен найти опубликованные дорожные карты"""
        # Arrange
        roadmap1 = Roadmap(
            roadmap_id="RM-PUB-001",
            title="Опубликованная карта 1",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step1 = Step(step_id="ST-PUB1", title="Шаг", description="Описание", order=1)
        roadmap1.add_step(step1)
        roadmap1.publish()
        self.repo.save(roadmap1)
        
        roadmap2 = Roadmap(
            roadmap_id="RM-PUB-002",
            title="Опубликованная карта 2",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-002"
        )
        step2 = Step(step_id="ST-PUB2", title="Шаг", description="Описание", order=1)
        roadmap2.add_step(step2)
        roadmap2.publish()
        self.repo.save(roadmap2)
        
        roadmap3 = Roadmap(
            roadmap_id="RM-DRAFT-001",
            title="Черновик",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step3 = Step(step_id="ST-DRAFT", title="Шаг", description="Описание", order=1)
        roadmap3.add_step(step3)
        self.repo.save(roadmap3)
        
        # Act
        published = self.repo.find_published(limit=10, offset=0)
        
        # Assert
        assert len(published) == 2
        assert all(r.status == "PUBLISHED" for r in published)

    def test_should_find_published_with_difficulty_filter(self):
        """Должен фильтровать опубликованные карты по сложности"""
        # Arrange
        beginner_difficulty = RoadmapDifficulty(
            level=DifficultyLevel.BEGINNER,
            estimated_weeks=4,
            min_hours_per_week=5
        )
        junior_difficulty = RoadmapDifficulty(
            level=DifficultyLevel.JUNIOR,
            estimated_weeks=6,
            min_hours_per_week=5
        )
        
        roadmap1 = Roadmap(
            roadmap_id="RM-BEG",
            title="Для новичков",
            description="Описание",
            difficulty=beginner_difficulty,
            author_id="AUTHOR-001"
        )
        step1 = Step(step_id="ST-BEG", title="Шаг", description="Описание", order=1)
        roadmap1.add_step(step1)
        roadmap1.publish()
        self.repo.save(roadmap1)
        
        roadmap2 = Roadmap(
            roadmap_id="RM-JUN",
            title="Для джунов",
            description="Описание",
            difficulty=junior_difficulty,
            author_id="AUTHOR-001"
        )
        step2 = Step(step_id="ST-JUN", title="Шаг", description="Описание", order=1)
        roadmap2.add_step(step2)
        roadmap2.publish()
        self.repo.save(roadmap2)
        
        # Act
        beginners = self.repo.find_published(limit=10, offset=0, difficulty_level="beginner")
        juniors = self.repo.find_published(limit=10, offset=0, difficulty_level="junior")
        
        # Assert
        assert len(beginners) == 1
        assert beginners[0].id == "RM-BEG"
        assert len(juniors) == 1
        assert juniors[0].id == "RM-JUN"

    def test_should_find_by_author(self):
        """Должен найти дорожные карты по автору"""
        # Arrange
        roadmap1 = Roadmap(
            roadmap_id="RM-AUTH-001",
            title="Карта автора 1",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-123"
        )
        step1 = Step(step_id="ST-A1", title="Шаг", description="Описание", order=1)
        roadmap1.add_step(step1)
        self.repo.save(roadmap1)
        
        roadmap2 = Roadmap(
            roadmap_id="RM-AUTH-002",
            title="Карта автора 2",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-123"
        )
        step2 = Step(step_id="ST-A2", title="Шаг", description="Описание", order=1)
        roadmap2.add_step(step2)
        self.repo.save(roadmap2)
        
        roadmap3 = Roadmap(
            roadmap_id="RM-OTHER",
            title="Другой автор",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-456"
        )
        step3 = Step(step_id="ST-O", title="Шаг", description="Описание", order=1)
        roadmap3.add_step(step3)
        self.repo.save(roadmap3)
        
        # Act
        author_roadmaps = self.repo.find_by_author("AUTHOR-123")
        
        # Assert
        assert len(author_roadmaps) == 2
        assert all(r._author_id == "AUTHOR-123" for r in author_roadmaps)

    def test_should_save_and_find_user_progress(self):
        """Должен сохранить и найти прогресс пользователя"""
        # Arrange
        # Сначала создаём карту
        roadmap = Roadmap(
            roadmap_id="RM-PROG-001",
            title="Карта для прогресса",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step1 = Step(step_id="ST-P1", title="Шаг 1", description="Описание", order=1)
        step2 = Step(step_id="ST-P2", title="Шаг 2", description="Описание", order=2)
        roadmap.add_step(step1)
        roadmap.add_step(step2)
        self.repo.save(roadmap)
        
        # Создаём прогресс
        progress = UserProgress("USER-001", "RM-PROG-001")
        progress.complete_step("ST-P1", None)
        progress.complete_step("ST-P2", "https://github.com/pr/1")
        
        # Act
        self.repo.save_progress(progress)
        found = self.repo.find_by_user_and_roadmap("USER-001", "RM-PROG-001")
        
        # Assert
        assert found is not None
        assert found.user_id == "USER-001"
        assert found.roadmap_id == "RM-PROG-001"
        assert len(found.completed_step_ids) == 2
        assert "ST-P1" in found.completed_step_ids
        assert "ST-P2" in found.completed_step_ids
        assert found.pr_links["ST-P2"] == "https://github.com/pr/1"

    def test_should_update_existing_user_progress(self):
        """Должен обновить существующий прогресс пользователя"""
        # Arrange
        roadmap = Roadmap(
            roadmap_id="RM-PROG-002",
            title="Карта для обновления",
            description="Описание",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        step = Step(step_id="ST-U1", title="Шаг", description="Описание", order=1)
        roadmap.add_step(step)
        self.repo.save(roadmap)
        
        progress = UserProgress("USER-002", "RM-PROG-002")
        self.repo.save_progress(progress)
        
        # Act - обновляем
        progress.complete_step("ST-U1", None)
        self.repo.save_progress(progress)
        
        # Assert
        found = self.repo.find_by_user_and_roadmap("USER-002", "RM-PROG-002")
        assert found is not None
        assert len(found.completed_step_ids) == 1
        assert "ST-U1" in found.completed_step_ids

    def test_should_return_none_for_nonexistent_user_progress(self):
        """Должен вернуть None для несуществующего прогресса"""
        found = self.repo.find_by_user_and_roadmap("USER-NONE", "RM-NONE")
        assert found is None

    def test_should_find_all_roadmaps(self):
        """Должен найти все дорожные карты"""
        # Arrange
        for i in range(3):
            roadmap = Roadmap(
                roadmap_id=f"RM-ALL-{i:03d}",
                title=f"Карта {i}",
                description="Описание",
                difficulty=self.difficulty,
                author_id="AUTHOR-001"
            )
            step = Step(step_id=f"ST-ALL-{i}", title=f"Шаг {i}", description="Описание", order=1)
            roadmap.add_step(step)
            self.repo.save(roadmap)
        
        # Act
        all_roadmaps = self.repo.find_all()
        
        # Assert
        assert len(all_roadmaps) >= 3