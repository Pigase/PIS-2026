from typing import List, Dict, Any

from application.service.roadmap_service import RoadmapService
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

# Импорт хендлеров команд
from application.command.handlers.create_roadmap_handler import CreateRoadmapHandler
from application.command.handlers.add_step_to_roadmap_handler import AddStepToRoadmapHandler
from application.command.handlers.publish_roadmap_handler import PublishRoadmapHandler
from application.command.handlers.archive_roadmap_handler import ArchiveRoadmapHandler
from application.command.handlers.complete_step_handler import CompleteStepHandler

# Импорт хендлеров запросов
from application.query.handlers.get_roadmap_by_id_handler import GetRoadmapByIdHandler
from application.query.handlers.list_published_roadmaps_handler import ListPublishedRoadmapsHandler
from application.query.handlers.get_user_progress_handler import GetUserProgressHandler
from application.query.handlers.list_roadmaps_by_author_handler import ListRoadmapsByAuthorHandler
from application.query.handlers.get_roadmap_progress_summary_handler import GetRoadmapProgressSummaryHandler


class RoadmapServiceImpl(RoadmapService):
    """Реализация фасада прикладного слоя"""

    def __init__(
        self,
        # Хендлеры команд
        create_roadmap_handler: CreateRoadmapHandler,
        add_step_handler: AddStepToRoadmapHandler,
        publish_roadmap_handler: PublishRoadmapHandler,
        archive_roadmap_handler: ArchiveRoadmapHandler,
        complete_step_handler: CompleteStepHandler,
        # Хендлеры запросов
        get_roadmap_by_id_handler: GetRoadmapByIdHandler,
        list_published_roadmaps_handler: ListPublishedRoadmapsHandler,
        get_user_progress_handler: GetUserProgressHandler,
        list_roadmaps_by_author_handler: ListRoadmapsByAuthorHandler,
        get_roadmap_progress_summary_handler: GetRoadmapProgressSummaryHandler
    ):
        # Хендлеры команд
        self._create_roadmap_handler = create_roadmap_handler
        self._add_step_handler = add_step_handler
        self._publish_roadmap_handler = publish_roadmap_handler
        self._archive_roadmap_handler = archive_roadmap_handler
        self._complete_step_handler = complete_step_handler

        # Хендлеры запросов
        self._get_roadmap_by_id_handler = get_roadmap_by_id_handler
        self._list_published_roadmaps_handler = list_published_roadmaps_handler
        self._get_user_progress_handler = get_user_progress_handler
        self._list_roadmaps_by_author_handler = list_roadmaps_by_author_handler
        self._get_roadmap_progress_summary_handler = get_roadmap_progress_summary_handler

    # ========== КОМАНДЫ ==========

    def create_roadmap(self, command: CreateRoadmapCommand) -> str:
        return self._create_roadmap_handler.handle(command)

    def add_step_to_roadmap(self, command: AddStepToRoadmapCommand) -> None:
        self._add_step_handler.handle(command)

    def publish_roadmap(self, command: PublishRoadmapCommand) -> None:
        self._publish_roadmap_handler.handle(command)

    def archive_roadmap(self, command: ArchiveRoadmapCommand) -> None:
        self._archive_roadmap_handler.handle(command)

    def complete_step(self, command: CompleteStepCommand) -> None:
        self._complete_step_handler.handle(command)

    # ========== ЗАПРОСЫ ==========

    def get_roadmap_by_id(self, query: GetRoadmapByIdQuery) -> RoadmapDto:
        return self._get_roadmap_by_id_handler.handle(query)

    def list_published_roadmaps(self, query: ListPublishedRoadmapsQuery) -> List[RoadmapListItemDto]:
        return self._list_published_roadmaps_handler.handle(query)

    def get_user_progress(self, query: GetUserProgressQuery) -> UserProgressDto:
        return self._get_user_progress_handler.handle(query)

    def list_roadmaps_by_author(self, query: ListRoadmapsByAuthorQuery) -> List[RoadmapListItemDto]:
        return self._list_roadmaps_by_author_handler.handle(query)

    def get_roadmap_progress_summary(self, query: GetRoadmapByIdQuery) -> Dict[str, Any]:
        return self._get_roadmap_progress_summary_handler.handle(query)