import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime

from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.models.user_progress import UserProgress
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from domain.exceptions.domain_exception import DomainException

# ============================================================================
# COMMANDS
# ============================================================================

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


# ============================================================================
# QUERIES
# ============================================================================

from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery
from application.query.get_user_progress_query import GetUserProgressQuery
from application.query.list_roadmaps_by_author_query import ListRoadmapsByAuthorQuery

from application.query.dto.roadmap_dto import RoadmapDto, StepDto
from application.query.dto.user_progress_dto import UserProgressDto
from application.query.dto.roadmap_list_item_dto import RoadmapListItemDto

from application.query.handlers.get_roadmap_by_id_handler import GetRoadmapByIdHandler
from application.query.handlers.list_published_roadmaps_handler import ListPublishedRoadmapsHandler
from application.query.handlers.get_user_progress_handler import GetUserProgressHandler
from application.query.handlers.list_roadmaps_by_author_handler import ListRoadmapsByAuthorHandler
from application.query.handlers.get_roadmap_progress_summary_handler import GetRoadmapProgressSummaryHandler


# ============================================================================
# SERVICE
# ============================================================================

from application.service.roadmap_service_impl import RoadmapServiceImpl


# ============================================================================
# TESTS FOR COMMANDS
# ============================================================================

class TestPublishRoadmapHandler:
    """Тесты для хендлера публикации дорожной карты"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.handler = PublishRoadmapHandler(self.mock_repository)

    def test_handle_publish_roadmap_success(self):
        roadmap = Mock()
        roadmap.status = "DRAFT"
        # Мокаем get_events, чтобы возвращал пустой список
        roadmap.get_events = Mock(return_value=[])
        self.mock_repository.find_by_id.return_value = roadmap

        command = PublishRoadmapCommand(roadmap_id="RM-001")
        self.handler.handle(command)

        roadmap.publish.assert_called_once()
        self.mock_repository.save.assert_called_once()

    def test_handle_publish_roadmap_not_found(self):
        self.mock_repository.find_by_id.return_value = None

        command = PublishRoadmapCommand(roadmap_id="RM-999")

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)


class TestArchiveRoadmapHandler:
    """Тесты для хендлера архивации дорожной карты"""

    def setup_method(self):
        self.mock_repository = Mock()
        self.handler = ArchiveRoadmapHandler(self.mock_repository)

    def test_handle_archive_roadmap_success(self):
        roadmap = Mock()
        # Мокаем get_events, чтобы возвращал пустой список
        roadmap.get_events = Mock(return_value=[])
        self.mock_repository.find_by_id.return_value = roadmap

        command = ArchiveRoadmapCommand(roadmap_id="RM-001")
        self.handler.handle(command)

        roadmap.archive.assert_called_once()
        self.mock_repository.save.assert_called_once()


class TestCompleteStepHandler:
    """Тесты для хендлера выполнения шага"""

    def setup_method(self):
        self.mock_roadmap_repo = Mock()
        self.mock_user_progress_repo = Mock()
        self.mock_notification = Mock()
        self.handler = CompleteStepHandler(
            self.mock_roadmap_repo,
            self.mock_user_progress_repo,
            self.mock_notification
        )

    def test_handle_complete_step_success(self):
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

        user_progress.complete_step.assert_called_once()
        self.mock_user_progress_repo.save_progress.assert_called_once()
        self.mock_notification.send_step_completed.assert_called_once()

    def test_handle_complete_step_roadmap_not_found(self):
        self.mock_roadmap_repo.find_by_id.return_value = None

        command = CompleteStepCommand(
            user_id="USER-001",
            roadmap_id="RM-999",
            step_id="ST-001"
        )

        with pytest.raises(DomainException, match="not found"):
            self.handler.handle(command)
            