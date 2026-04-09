"""
Тесты для CQRS проекций

Проверка:
- Синхронизация Read Model при получении событий
- Корректность обновления roadmap_views
- Корректность обновления user_progress_views
"""

import pytest
import json
from datetime import datetime
from unittest.mock import Mock, patch

from domain.events.domain_events import (
    RoadmapCreated,
    StepAddedToRoadmap,
    RoadmapPublished,
    RoadmapArchived,
    RoadmapDescriptionUpdated
)

from cqrs.projection.roadmap_projection import RoadmapProjection, UserProgressProjection, EventBus
from infrastructure.config.database import db


class TestRoadmapProjection:
    """Тесты проекции дорожных карт"""

    def setup_method(self):
        """Подготовка: очистка таблиц перед каждым тестом"""
        db.connect()
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM user_progress_views")
        self.projection = RoadmapProjection()

    def teardown_method(self):
        """Очистка после тестов"""
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM user_progress_views")
        db.close()

    def test_on_roadmap_created_should_insert_view(self):
        """Должен вставить запись в roadmap_views при событии RoadmapCreated"""
        # Arrange
        event = RoadmapCreated(
            roadmap_id="RM-TEST-001",
            title="Тестовая карта",
            description="Описание",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            occurred_at=datetime.now()
        )

        # Act
        self.projection.on_roadmap_created(event)

        # Assert
        result = db.execute_query(
            "SELECT roadmap_id, title, status, author_id FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-TEST-001",)
        )
        assert len(result) == 1
        assert result[0]['roadmap_id'] == "RM-TEST-001"
        assert result[0]['title'] == "Тестовая карта"
        assert result[0]['status'] == "DRAFT"
        assert result[0]['author_id'] == "AUTHOR-001"


    def test_on_roadmap_published_should_update_status(self):
        """Должен обновить статус на PUBLISHED при публикации"""
        # Arrange
        create_event = RoadmapCreated(
            roadmap_id="RM-TEST-003",
            title="Карта для публикации",
            description="Описание",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_created(create_event)

        # Act
        publish_event = RoadmapPublished(
            roadmap_id="RM-TEST-003",
            title="Карта для публикации",
            step_count=3,
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_published(publish_event)

        # Assert
        result = db.execute_query(
            "SELECT status, published_at FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-TEST-003",)
        )
        assert result[0]['status'] == "PUBLISHED"
        assert result[0]['published_at'] is not None

    def test_on_roadmap_archived_should_update_status(self):
        """Должен обновить статус на ARCHIVED при архивации"""
        # Arrange
        create_event = RoadmapCreated(
            roadmap_id="RM-TEST-004",
            title="Карта для архивации",
            description="Описание",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_created(create_event)

        # Act
        archive_event = RoadmapArchived(
            roadmap_id="RM-TEST-004",
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_archived(archive_event)

        # Assert
        result = db.execute_query(
            "SELECT status, archived_at FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-TEST-004",)
        )
        assert result[0]['status'] == "ARCHIVED"
        assert result[0]['archived_at'] is not None

    def test_on_description_updated_should_update_description(self):
        """Должен обновить описание карты"""
        # Arrange
        create_event = RoadmapCreated(
            roadmap_id="RM-TEST-005",
            title="Карта",
            description="Старое описание",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_created(create_event)

        # Act
        update_event = RoadmapDescriptionUpdated(
            roadmap_id="RM-TEST-005",
            old_description="Старое описание",
            new_description="Новое описание",
            occurred_at=datetime.now()
        )
        self.projection.on_roadmap_description_updated(update_event)

        # Assert
        result = db.execute_query(
            "SELECT description FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-TEST-005",)
        )
        assert result[0]['description'] == "Новое описание"


class TestEventBus:
    """Тесты Event Bus"""

    def setup_method(self):
        db.connect()
        db.execute_query("DELETE FROM roadmap_views")
        self.event_bus = EventBus()

    def teardown_method(self):
        db.execute_query("DELETE FROM roadmap_views")
        db.close()

    def test_event_bus_calls_correct_handler(self):
        """Event Bus должен вызвать правильный обработчик для события"""
        # Arrange
        event = RoadmapCreated(
            roadmap_id="RM-TEST-006",
            title="Тест",
            description="Описание",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            occurred_at=datetime.now()
        )

        # Act
        self.event_bus.publish(event)

        # Assert - проверяем что запись создана
        result = db.execute_query(
            "SELECT roadmap_id FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-TEST-006",)
        )
        assert len(result) == 1

    def test_event_bus_handles_unknown_event(self):
        """Event Bus должен игнорировать неизвестные события"""
        # Arrange
        class UnknownEvent:
            pass

        unknown = UnknownEvent()

        # Act & Assert - не должно быть ошибки
        self.event_bus.publish(unknown)


class TestUserProgressProjection:
    """Тесты проекции прогресса пользователя"""

    def setup_method(self):
        db.connect()
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM user_progress_views")
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmaps")
        
        self.projection = UserProgressProjection()
        
        # Создаём тестовую карту
        db.execute_query("""
            INSERT INTO roadmaps (id, title, description, difficulty_level, author_id, status, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, ("RM-PROG-TEST", "Тестовая карта", "Описание", "beginner", "AUTHOR-001", "DRAFT", datetime.now(), datetime.now()))
        
        # Создаём тестовые шаги
        db.execute_query("""
            INSERT INTO steps (id, roadmap_id, title, description, "order", required_pr)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, ("ST-001", "RM-PROG-TEST", "Шаг 1", "Описание", 1, False))
        db.execute_query("""
            INSERT INTO steps (id, roadmap_id, title, description, "order", required_pr)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, ("ST-002", "RM-PROG-TEST", "Шаг 2", "Описание", 2, False))
        
        # Обновляем roadmap_view
        db.execute_query("""
            INSERT INTO roadmap_views (roadmap_id, title, description, status, author_id, difficulty_level, 
                                       estimated_weeks, min_hours_per_week, total_hours, steps_count, steps_with_pr_count, steps_titles, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, ("RM-PROG-TEST", "Тестовая карта", "Описание", "DRAFT", "AUTHOR-001", "beginner", 4, 5, 20, 2, 0, json.dumps(["Шаг 1", "Шаг 2"]), datetime.now()))

    def teardown_method(self):
        db.execute_query("DELETE FROM user_progress_views")
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM roadmaps")
        db.close()

    def test_update_user_progress_view_creates_new_record(self):
        """Должен создать новую запись в user_progress_views"""
        # Arrange - создаём прогресс пользователя
        db.execute_query("""
            INSERT INTO user_progress (user_id, roadmap_id, completed_step_ids, started_at)
            VALUES (%s, %s, %s, %s)
        """, ("USER-001", "RM-PROG-TEST", json.dumps(["ST-001"]), datetime.now()))

        # Act
        self.projection.update_user_progress_view("USER-001", "RM-PROG-TEST")

        # Assert
        result = db.execute_query(
            "SELECT user_id, roadmap_id, completed_count, total_steps, percentage FROM user_progress_views WHERE user_id = %s AND roadmap_id = %s",
            ("USER-001", "RM-PROG-TEST")
        )
        assert len(result) == 1
        assert result[0]['user_id'] == "USER-001"
        assert result[0]['roadmap_id'] == "RM-PROG-TEST"
        assert result[0]['completed_count'] == 1
        assert result[0]['total_steps'] == 2
        assert result[0]['percentage'] == 50.0

    def test_update_user_progress_view_updates_existing_record(self):
        """Должен обновить существующую запись в user_progress_views"""
        # Arrange - создаём прогресс и проекцию
        db.execute_query("""
            INSERT INTO user_progress (user_id, roadmap_id, completed_step_ids, started_at)
            VALUES (%s, %s, %s, %s)
        """, ("USER-002", "RM-PROG-TEST", json.dumps(["ST-001"]), datetime.now()))
        self.projection.update_user_progress_view("USER-002", "RM-PROG-TEST")
        
        # Обновляем прогресс - добавляем второй шаг
        db.execute_query("""
            UPDATE user_progress 
            SET completed_step_ids = %s, completed_at = %s
            WHERE user_id = %s AND roadmap_id = %s
        """, (json.dumps(["ST-001", "ST-002"]), datetime.now(), "USER-002", "RM-PROG-TEST"))

        # Act
        self.projection.update_user_progress_view("USER-002", "RM-PROG-TEST")

        # Assert
        result = db.execute_query(
            "SELECT completed_count, percentage, is_completed FROM user_progress_views WHERE user_id = %s AND roadmap_id = %s",
            ("USER-002", "RM-PROG-TEST")
        )
        assert result[0]['completed_count'] == 2
        assert result[0]['percentage'] == 100.0
        assert result[0]['is_completed'] is True


class TestIntegrationWithRealEvents:
    """Интеграционные тесты с реальными событиями"""

    def setup_method(self):
        db.connect()
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM user_progress_views")
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmaps")

    def teardown_method(self):
        db.execute_query("DELETE FROM roadmap_views")
        db.execute_query("DELETE FROM user_progress_views")
        db.execute_query("DELETE FROM user_progress")
        db.execute_query("DELETE FROM steps")
        db.execute_query("DELETE FROM roadmaps")
        db.close()

    def test_full_roadmap_lifecycle_sync(self):
        """Тест полного жизненного цикла синхронизации"""
        event_bus = EventBus()
        
        # 1. Создание карты
        create_event = RoadmapCreated(
            roadmap_id="RM-FULL-001",
            title="Полный цикл",
            description="Тест жизненного цикла",
            author_id="AUTHOR-001",
            difficulty_level="junior",
            occurred_at=datetime.now()
        )
        event_bus.publish(create_event)
        
        # Проверяем создание
        result = db.execute_query(
            "SELECT status, steps_count FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-FULL-001",)
        )
        assert result[0]['status'] == "DRAFT"
        assert result[0]['steps_count'] == 0
        
        # 2. Добавление шагов
        step_event = StepAddedToRoadmap(
            roadmap_id="RM-FULL-001",
            step_id="ST-FULL-001",
            step_title="Шаг 1",
            step_order=1,
            occurred_at=datetime.now()
        )
        event_bus.publish(step_event)
        
        step_event2 = StepAddedToRoadmap(
            roadmap_id="RM-FULL-001",
            step_id="ST-FULL-002",
            step_title="Шаг 2",
            step_order=2,
            occurred_at=datetime.now()
        )
        event_bus.publish(step_event2)
        
        # Проверяем шаги
        result = db.execute_query(
            "SELECT steps_count FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-FULL-001",)
        )
        assert result[0]['steps_count'] == 2
        
        # 3. Публикация
        publish_event = RoadmapPublished(
            roadmap_id="RM-FULL-001",
            title="Полный цикл",
            step_count=2,
            occurred_at=datetime.now()
        )
        event_bus.publish(publish_event)
        
        # Проверяем статус
        result = db.execute_query(
            "SELECT status, published_at FROM roadmap_views WHERE roadmap_id = %s",
            ("RM-FULL-001",)
        )
        assert result[0]['status'] == "PUBLISHED"
        assert result[0]['published_at'] is not None