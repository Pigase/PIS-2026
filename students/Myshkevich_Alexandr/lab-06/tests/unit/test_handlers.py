"""
Юнит-тесты для Application Layer (Command Handlers)

Проверка:
- Хендлеры вызывают нужные методы репозитория
- Хендлеры вызывают доменные методы
- Обработка ошибок
"""

import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime

from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.models.user_progress import UserProgress
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from domain.exceptions.domain_exception import DomainException

from application.command.create_roadmap_command import CreateRoadmapCommand
from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand
from application.command.publish_roadmap_command import PublishRoadmapCommand
from application.command.archive_roadmap_command import ArchiveRoadmapCommand
from application.command.complete_step_command import CompleteStepCommand

from application.command.handlers.create_roadmap_handler import CreateRoadmapHandler
from application.command.handlers.add_step_to_roadmap_handler import AddStepToRoadmapHandler
from application.command.handlers.publish_roadmap_handler import PublishRoadmapHandler
from application.command.handlers.archive_roadmap_handler import ArchiveRoadmapHandler
from application.command.handlers.complete_step_handler import CompleteStepHandler


class TestCreateRoadmapHandler:
    """Тесты хендлера создания дорожной карты"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.mock_notification = Mock()
        self.handler = CreateRoadmapHandler(
            self.mock_repository,
            self.mock_notification
        )

    def test_handle_creates_and_saves_roadmap(self):
        """Хендлер должен создать карту и сохранить её"""
        command = CreateRoadmapCommand(
            title="Test Roadmap",
            description="Test Description",
            author_id="AUTHOR-001",
            difficulty_level="beginner",
            steps=["Step 1", "Step 2"]
        )

        roadmap_id = self.handler.handle(command)

        assert roadmap_id.startswith("RM-")
        self.mock_repository.save.assert_called_once()
        self.mock_notification.send_step_completed.assert_called_once()

    def test_handle_raises_error_on_empty_title(self):
        """Команда сама валидирует пустое название"""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            CreateRoadmapCommand(
                title="",
                description="Description",
                author_id="AUTHOR-001",
                difficulty_level="beginner",
                steps=["Step 1"]
            )


class TestAddStepToRoadmapHandler:
    """Тесты хендлера добавления шага"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.handler = AddStepToRoadmapHandler(self.mock_repository)

    def test_handle_adds_step_to_existing_roadmap(self):
        """Хендлер должен добавить шаг в существующую карту"""
        roadmap = Mock()
        roadmap.steps = []
        roadmap.get_events = Mock(return_value=[])  # Добавляем mock для get_events
        self.mock_repository.find_by_id.return_value = roadmap

        command = AddStepToRoadmapCommand(
            roadmap_id="RM-001",
            step_title="New Step",
            step_description="Step Description",
            step_order=1,
            requires_pr=False
        )

        self.handler.handle(command)

        roadmap.add_step.assert_called_once()
        self.mock_repository.save.assert_called_once()

    def test_handle_raises_error_if_roadmap_not_found(self):
        """Хендлер должен выбросить ошибку если карта не найдена"""
        self.mock_repository.find_by_id.return_value = None

        command = AddStepToRoadmapCommand(
            roadmap_id="RM-999",
            step_title="Step",
            step_description="Desc",
            step_order=1,
            requires_pr=False
        )

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)


class TestPublishRoadmapHandler:
    """Тесты хендлера публикации карты"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.handler = PublishRoadmapHandler(self.mock_repository)

    def test_handle_publishes_roadmap(self):
        """Хендлер должен опубликовать карту"""
        roadmap = Mock()
        roadmap.status = "DRAFT"
        roadmap.get_events = Mock(return_value=[])  # Добавляем mock для get_events
        self.mock_repository.find_by_id.return_value = roadmap

        command = PublishRoadmapCommand(roadmap_id="RM-001")
        self.handler.handle(command)

        roadmap.publish.assert_called_once()
        self.mock_repository.save.assert_called_once()

    def test_handle_raises_error_if_roadmap_not_found(self):
        """Хендлер должен выбросить ошибку если карта не найдена"""
        self.mock_repository.find_by_id.return_value = None

        command = PublishRoadmapCommand(roadmap_id="RM-999")

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)


class TestArchiveRoadmapHandler:
    """Тесты хендлера архивации карты"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.handler = ArchiveRoadmapHandler(self.mock_repository)

    def test_handle_archives_roadmap(self):
        """Хендлер должен архивировать карту"""
        roadmap = Mock()
        roadmap.get_events = Mock(return_value=[])  # Добавляем mock для get_events
        self.mock_repository.find_by_id.return_value = roadmap

        command = ArchiveRoadmapCommand(roadmap_id="RM-001")
        self.handler.handle(command)

        roadmap.archive.assert_called_once()
        self.mock_repository.save.assert_called_once()

    def test_handle_raises_error_if_roadmap_not_found(self):
        """Хендлер должен выбросить ошибку если карта не найдена"""
        self.mock_repository.find_by_id.return_value = None

        command = ArchiveRoadmapCommand(roadmap_id="RM-999")

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)


class TestCompleteStepHandler:
    """Тесты хендлера выполнения шага"""

    def setup_method(self):
        self.mock_roadmap_repo = Mock()
        self.mock_user_progress_repo = Mock()
        self.mock_notification = Mock()
        self.handler = CompleteStepHandler(
            self.mock_roadmap_repo,
            self.mock_user_progress_repo,
            self.mock_notification
        )

    def test_handle_completes_step(self):
        """Хендлер должен выполнить шаг пользователя"""
        roadmap = Mock()
        step_mock = Mock()
        step_mock.id = "ST-001"
        step_mock.title = "Git"
        roadmap.steps = [step_mock]
        self.mock_roadmap_repo.find_by_id.return_value = roadmap

        user_progress = Mock()
        self.mock_user_progress_repo.find_by_user_and_roadmap.return_value = user_progress

        command = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id="RM-001",
            step_id="ST-001"
        )

        self.handler.handle(command)

        user_progress.complete_step.assert_called_once_with("ST-001", None)
        self.mock_user_progress_repo.save_progress.assert_called_once()
        self.mock_notification.send_step_completed.assert_called_once_with(
            user_id="USER-001",
            step_title="Git"
        )

    def test_handle_creates_new_progress_if_not_exists(self):
        """Хендлер должен создать новый прогресс если его нет"""
        roadmap = Mock()
        step_mock = Mock()
        step_mock.id = "ST-001"
        step_mock.title = "Git"
        roadmap.steps = [step_mock]
        self.mock_roadmap_repo.find_by_id.return_value = roadmap

        self.mock_user_progress_repo.find_by_user_and_roadmap.return_value = None

        command = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id="RM-001",
            step_id="ST-001"
        )

        self.handler.handle(command)

        self.mock_user_progress_repo.save_progress.assert_called_once()

    def test_handle_raises_error_if_roadmap_not_found(self):
        """Хендлер должен выбросить ошибку если карта не найдена"""
        self.mock_roadmap_repo.find_by_id.return_value = None

        command = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id="RM-999",
            step_id="ST-001"
        )

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)

    def test_handle_raises_error_if_step_not_found(self):
        """Хендлер должен выбросить ошибку если шаг не найден"""
        roadmap = Mock()
        roadmap.steps = []
        self.mock_roadmap_repo.find_by_id.return_value = roadmap

        command = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id="RM-001",
            step_id="ST-999"
        )

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)