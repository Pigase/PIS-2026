"""Dependency Injection контейнер"""

from infrastructure.adapter.out.postgres_roadmap_repository import PostgresRoadmapRepository
from infrastructure.adapter.out.console_notification_service import ConsoleNotificationService
from infrastructure.event_bus.rabbitmq_publisher import RabbitMQPublisher  # ДОБАВИТЬ
from application.service.roadmap_service_impl import RoadmapServiceImpl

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


class DependencyContainer:
    """DI-контейнер: связывает порты и адаптеры"""

    def __init__(self):
        # Исходящие адаптеры (PostgreSQL)
        self.roadmap_repository = PostgresRoadmapRepository()
        self.notification_service = ConsoleNotificationService()
        
        # RabbitMQ Publisher (добавляем, можно передать None если не нужен)
        self.rabbitmq_publisher = RabbitMQPublisher()  # ДОБАВИТЬ

        # Хендлеры команд
        self.create_roadmap_handler = CreateRoadmapHandler(
            self.roadmap_repository,
            self.notification_service
        )
        self.add_step_handler = AddStepToRoadmapHandler(self.roadmap_repository)
        self.publish_roadmap_handler = PublishRoadmapHandler(self.roadmap_repository)
        self.archive_roadmap_handler = ArchiveRoadmapHandler(self.roadmap_repository)
        self.complete_step_handler = CompleteStepHandler(
            self.roadmap_repository,
            self.roadmap_repository,
            self.notification_service,
            self.rabbitmq_publisher  # ДОБАВИТЬ (четвёртый параметр)
        )

        # Хендлеры запросов
        self.get_roadmap_by_id_handler = GetRoadmapByIdHandler(self.roadmap_repository)
        self.list_published_roadmaps_handler = ListPublishedRoadmapsHandler(self.roadmap_repository)
        self.get_user_progress_handler = GetUserProgressHandler(
            self.roadmap_repository,
            self.roadmap_repository
        )
        self.list_roadmaps_by_author_handler = ListRoadmapsByAuthorHandler(self.roadmap_repository)
        self.get_roadmap_progress_summary_handler = GetRoadmapProgressSummaryHandler(
            self.roadmap_repository,
            self.roadmap_repository
        )

        # Application Service
        self.roadmap_service = RoadmapServiceImpl(
            create_roadmap_handler=self.create_roadmap_handler,
            add_step_handler=self.add_step_handler,
            publish_roadmap_handler=self.publish_roadmap_handler,
            archive_roadmap_handler=self.archive_roadmap_handler,
            complete_step_handler=self.complete_step_handler,
            get_roadmap_by_id_handler=self.get_roadmap_by_id_handler,
            list_published_roadmaps_handler=self.list_published_roadmaps_handler,
            get_user_progress_handler=self.get_user_progress_handler,
            list_roadmaps_by_author_handler=self.list_roadmaps_by_author_handler,
            get_roadmap_progress_summary_handler=self.get_roadmap_progress_summary_handler
        )

    def get_roadmap_service(self):
        """Вернуть сервис дорожных карт"""
        return self.roadmap_service