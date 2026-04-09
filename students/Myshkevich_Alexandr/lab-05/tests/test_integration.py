"""Интеграционные тесты для репозитория и контроллера"""

import pytest
import json
from datetime import datetime
from unittest.mock import Mock

from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.models.user_progress import UserProgress
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from domain.exceptions.domain_exception import DomainException

from infrastructure.adapter.out.in_memory_roadmap_repository import InMemoryRoadmapRepository
from infrastructure.adapter.out.console_notification_service import ConsoleNotificationService
from infrastructure.adapter.on.roadmap_controller import RoadmapController

from application.service.roadmap_service_impl import RoadmapServiceImpl
from application.command.create_roadmap_command import CreateRoadmapCommand
from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand
from application.command.publish_roadmap_command import PublishRoadmapCommand
from application.command.complete_step_command import CompleteStepCommand
from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery
from application.query.get_user_progress_query import GetUserProgressQuery

from application.command.handlers.create_roadmap_handler import CreateRoadmapHandler
from application.command.handlers.add_step_to_roadmap_handler import AddStepToRoadmapHandler
from application.command.handlers.publish_roadmap_handler import PublishRoadmapHandler
from application.command.handlers.archive_roadmap_handler import ArchiveRoadmapHandler
from application.command.handlers.complete_step_handler import CompleteStepHandler
from application.query.handlers.get_roadmap_by_id_handler import GetRoadmapByIdHandler
from application.query.handlers.list_published_roadmaps_handler import ListPublishedRoadmapsHandler
from application.query.handlers.get_user_progress_handler import GetUserProgressHandler
from application.query.handlers.list_roadmaps_by_author_handler import ListRoadmapsByAuthorHandler


# ============================================================================
# FIXTURES
# ============================================================================

class TestSetup:
    """Настройка тестового окружения"""

    def setup_method(self):
        # Репозиторий и сервисы
        self.roadmap_repository = InMemoryRoadmapRepository()
        self.notification_service = ConsoleNotificationService()

        # Хендлеры команд
        self.create_handler = CreateRoadmapHandler(
            self.roadmap_repository,
            self.notification_service
        )
        self.add_step_handler = AddStepToRoadmapHandler(self.roadmap_repository)
        self.publish_handler = PublishRoadmapHandler(self.roadmap_repository)
        self.archive_handler = ArchiveRoadmapHandler(self.roadmap_repository)
        self.complete_handler = CompleteStepHandler(
            self.roadmap_repository,
            self.roadmap_repository,
            self.notification_service
        )

        # Хендлеры запросов
        self.get_by_id_handler = GetRoadmapByIdHandler(self.roadmap_repository)
        self.list_published_handler = ListPublishedRoadmapsHandler(self.roadmap_repository)
        self.get_progress_handler = GetUserProgressHandler(
            self.roadmap_repository,
            self.roadmap_repository
        )
        self.list_by_author_handler = ListRoadmapsByAuthorHandler(self.roadmap_repository)

        # Сервис
        self.roadmap_service = RoadmapServiceImpl(
            create_roadmap_handler=self.create_handler,
            add_step_handler=self.add_step_handler,
            publish_roadmap_handler=self.publish_handler,
            archive_roadmap_handler=self.archive_handler,
            complete_step_handler=self.complete_handler,
            get_roadmap_by_id_handler=self.get_by_id_handler,
            list_published_roadmaps_handler=self.list_published_handler,
            get_user_progress_handler=self.get_progress_handler,
            list_roadmaps_by_author_handler=self.list_by_author_handler,
            get_roadmap_progress_summary_handler=None
        )

        # Контроллер
        self.controller = RoadmapController(self.roadmap_service)

        # Тестовые данные
        self.test_roadmap_id = None


# ============================================================================
# ТЕСТЫ РЕПОЗИТОРИЯ
# ============================================================================

class TestRepository:
    """Тесты репозитория"""

    def setup_method(self):
        self.repo = InMemoryRoadmapRepository()

        self.difficulty = RoadmapDifficulty(
            level=DifficultyLevel.BEGINNER,
            estimated_weeks=4,
            min_hours_per_week=5
        )
        self.roadmap = Roadmap(
            roadmap_id="RM-TEST-001",
            title="Test Roadmap",
            description="Test Description",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )

    def test_save_and_find_by_id(self):
        """Тест сохранения и поиска по ID"""
        self.repo.save(self.roadmap)
        found = self.repo.find_by_id("RM-TEST-001")
        assert found is not None
        assert found.id == "RM-TEST-001"
        assert found.title == "Test Roadmap"

    def test_find_by_id_not_found(self):
        """Тест поиска несуществующей карты"""
        found = self.repo.find_by_id("RM-NOT-EXIST")
        assert found is None

    def test_save_progress_and_find(self):
        """Тест сохранения прогресса пользователя"""
        progress = UserProgress("USER-001", "RM-TEST-001")
        progress.complete_step("STEP-001", None)
        self.repo.save_progress(progress)

        found = self.repo.find_by_user_and_roadmap("USER-001", "RM-TEST-001")
        assert found is not None
        assert found.user_id == "USER-001"
        assert found.roadmap_id == "RM-TEST-001"


# ============================================================================
# ТЕСТЫ КОМАНД
# ============================================================================

class TestCommands(TestSetup):
    """Тесты команд"""

    def test_create_roadmap_success(self):
        """Тест успешного создания дорожной карты"""
        command = CreateRoadmapCommand(
            title="New Roadmap",
            description="New Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1", "Step 2", "Step 3"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(command)
        self.test_roadmap_id = roadmap_id

        assert roadmap_id.startswith("RM-")
        found = self.roadmap_repository.find_by_id(roadmap_id)
        assert found is not None
        assert found.title == "New Roadmap"
        assert len(found.steps) == 3

    def test_create_roadmap_empty_title(self):
        """Тест создания карты с пустым названием"""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            command = CreateRoadmapCommand(
                title="",
                description="Description",
                author_id="AUTHOR-001",
                difficulty_level="beginner",
                steps=["Step 1"]
           )
    def test_add_step_to_roadmap_success(self):
        """Тест успешного добавления шага"""
        # Сначала создадим карту
        create_cmd = CreateRoadmapCommand(
            title="Test Roadmap",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Initial Step"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)

        # Добавляем шаг
        add_cmd = AddStepToRoadmapCommand(
            roadmap_id=roadmap_id,
            step_title="New Step",
            step_description="New Step Description",
            step_order=2,
            requires_pr=True
        )
        self.roadmap_service.add_step_to_roadmap(add_cmd)

        roadmap = self.roadmap_repository.find_by_id(roadmap_id)
        assert len(roadmap.steps) == 2
        assert roadmap.steps[1].title == "New Step"
        assert roadmap.steps[1].required_pr is True

    def test_publish_roadmap_success(self):
        """Тест успешной публикации карты"""
        # Создаём карту с шагом
        create_cmd = CreateRoadmapCommand(
            title="Publish Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)

        # Публикуем
        publish_cmd = PublishRoadmapCommand(roadmap_id=roadmap_id)
        self.roadmap_service.publish_roadmap(publish_cmd)

        roadmap = self.roadmap_repository.find_by_id(roadmap_id)
        assert roadmap.status == "PUBLISHED"

    def test_publish_empty_roadmap_fails(self):
        """Тест публикации пустой карты (без шагов)"""
        # Создаём карту без шагов
        roadmap = Roadmap(
            roadmap_id="RM-EMPTY",
            title="Empty Roadmap",
            description="No steps",
            difficulty=RoadmapDifficulty(level=DifficultyLevel.BEGINNER, estimated_weeks=4, min_hours_per_week=5),
            author_id="AUTHOR-001"
        )
        self.roadmap_repository.save(roadmap)

        publish_cmd = PublishRoadmapCommand(roadmap_id="RM-EMPTY")
        with pytest.raises(DomainException, match="должна содержать минимум 1 шаг"):
            self.roadmap_service.publish_roadmap(publish_cmd)

    def test_complete_step_success(self):
        """Тест успешного выполнения шага"""
        # Создаём карту
        create_cmd = CreateRoadmapCommand(
            title="Complete Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1", "Step 2"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)
        roadmap = self.roadmap_repository.find_by_id(roadmap_id)
        step_id = roadmap.steps[0].id

        # Выполняем шаг
        complete_cmd = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id=roadmap_id,
            step_id=step_id
        )
        self.roadmap_service.complete_step(complete_cmd)

        progress = self.roadmap_repository.find_by_user_and_roadmap("USER-001", roadmap_id)
        assert progress is not None
        assert step_id in progress.completed_step_ids


# ============================================================================
# ТЕСТЫ ЗАПРОСОВ
# ============================================================================

class TestQueries(TestSetup):
    """Тесты запросов"""

    def test_get_roadmap_by_id_success(self):
        """Тест получения карты по ID"""
        # Создаём карту
        create_cmd = CreateRoadmapCommand(
            title="Get Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)

        # Получаем
        query = GetRoadmapByIdQuery(roadmap_id=roadmap_id)
        result = self.roadmap_service.get_roadmap_by_id(query)

        assert result.roadmap_id == roadmap_id
        assert result.title == "Get Test"
        assert result.status == "DRAFT"

    def test_list_published_roadmaps(self):
        """Тест получения списка опубликованных карт"""
        # Создаём и публикуем карту
        create_cmd = CreateRoadmapCommand(
            title="Published Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)
        publish_cmd = PublishRoadmapCommand(roadmap_id=roadmap_id)
        self.roadmap_service.publish_roadmap(publish_cmd)

        # Получаем список
        query = ListPublishedRoadmapsQuery(limit=10, offset=0)
        results = self.roadmap_service.list_published_roadmaps(query)

        assert len(results) >= 1
        found = any(r.roadmap_id == roadmap_id for r in results)
        assert found is True

    def test_get_user_progress(self):
        """Тест получения прогресса пользователя"""
        # Создаём карту и выполняем шаг
        create_cmd = CreateRoadmapCommand(
            title="Progress Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1", "Step 2"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)
        roadmap = self.roadmap_repository.find_by_id(roadmap_id)
        step_id = roadmap.steps[0].id

        complete_cmd = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id=roadmap_id,
            step_id=step_id
        )
        self.roadmap_service.complete_step(complete_cmd)

        # Получаем прогресс
        query = GetUserProgressQuery(user_id="USER-001", roadmap_id=roadmap_id)
        result = self.roadmap_service.get_user_progress(query)

        assert result.user_id == "USER-001"
        assert result.roadmap_id == roadmap_id
        assert result.completed_count == 1
        assert result.total_steps == 2
        assert result.percentage == 50.0


# ============================================================================
# ТЕСТЫ КОНТРОЛЛЕРА
# ============================================================================

class TestController(TestSetup):
    """Тесты REST контроллера"""

    def test_controller_create_roadmap(self):
        """Тест создания карты через контроллер"""
        body = {
            "title": "Controller Test",
            "description": "Test Description",
            "author_id": "AUTHOR-001",
            "difficulty_level": "beginner",
            "steps": ["Step 1", "Step 2"]
        }
        status, response = self.controller._create_roadmap(body)

        assert status == 201
        assert "roadmap_id" in response
        assert response["message"] == "Roadmap created successfully"

    def test_controller_create_roadmap_invalid(self):
        """Тест создания карты с невалидными данными"""
        body = {
            "title": "",
            "description": "Test",
            "author_id": "AUTHOR-001",
            "difficulty_level": "beginner",
            "steps": ["Step 1"]
        }
        status, response = self.controller._create_roadmap(body)

        assert status == 400
        assert "error" in response

    def test_controller_get_roadmap(self):
        """Тест получения карты через контроллер"""
        # Сначала создаём карту
        create_cmd = CreateRoadmapCommand(
            title="Controller Get Test",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1"]
        )
        roadmap_id = self.roadmap_service.create_roadmap(create_cmd)

        # Получаем через контроллер
        status, response = self.controller._get_roadmap(roadmap_id)

        assert status == 200
        assert response["roadmap_id"] == roadmap_id
        assert response["title"] == "Controller Get Test"

    def test_controller_get_roadmap_not_found(self):
        """Тест получения несуществующей карты"""
        status, response = self.controller._get_roadmap("RM-NOT-EXIST")

        assert status == 404
        assert "error" in response


# ============================================================================
# ЗАПУСК ТЕСТОВ
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])