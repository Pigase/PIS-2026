from abc import ABC, abstractmethod
from typing import List, Dict, Any

from application.command.create_roadmap_command import CreateRoadmapCommand
from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand
from application.command.publish_roadmap_command import PublishRoadmapCommand
from application.command.archive_roadmap_command import ArchiveRoadmapCommand
from application.command.complete_step_command import CompleteStepCommand

from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery
from application.query.get_user_progress_query import GetUserProgressQuery
from application.query.list_roadmaps_by_author_query import ListRoadmapsByAuthorQuery

from application.query.dto.roadmap_dto import RoadmapDto
from application.query.dto.roadmap_list_item_dto import RoadmapListItemDto
from application.query.dto.user_progress_dto import UserProgressDto


class RoadmapService(ABC):
    """Фасад прикладного слоя. Объединяет команды и запросы."""

    # ========== КОМАНДЫ (изменяют состояние) ==========

    @abstractmethod
    def create_roadmap(self, command: CreateRoadmapCommand) -> str:
        """Создать дорожную карту. Возвращает ID."""
        pass

    @abstractmethod
    def add_step_to_roadmap(self, command: AddStepToRoadmapCommand) -> None:
        """Добавить шаг в дорожную карту."""
        pass

    @abstractmethod
    def publish_roadmap(self, command: PublishRoadmapCommand) -> None:
        """Опубликовать дорожную карту."""
        pass

    @abstractmethod
    def archive_roadmap(self, command: ArchiveRoadmapCommand) -> None:
        """Архивировать дорожную карту."""
        pass

    @abstractmethod
    def complete_step(self, command: CompleteStepCommand) -> None:
        """Отметить шаг как выполненный."""
        pass

    # ========== ЗАПРОСЫ (только чтение) ==========

    @abstractmethod
    def get_roadmap_by_id(self, query: GetRoadmapByIdQuery) -> RoadmapDto:
        """Получить дорожную карту по ID."""
        pass

    @abstractmethod
    def list_published_roadmaps(self, query: ListPublishedRoadmapsQuery) -> List[RoadmapListItemDto]:
        """Получить список опубликованных дорожных карт."""
        pass

    @abstractmethod
    def get_user_progress(self, query: GetUserProgressQuery) -> UserProgressDto:
        """Получить прогресс пользователя по дорожной карте."""
        pass

    @abstractmethod
    def list_roadmaps_by_author(self, query: ListRoadmapsByAuthorQuery) -> List[RoadmapListItemDto]:
        """Получить список дорожных карт автора."""
        pass

    @abstractmethod
    def get_roadmap_progress_summary(self, query: GetRoadmapByIdQuery) -> Dict[str, Any]:
        """Получить сводку прогресса по дорожной карте."""
        pass