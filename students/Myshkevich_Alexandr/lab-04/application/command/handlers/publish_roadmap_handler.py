from application.port.out.roadmap_repository import RoadmapRepository
from application.command.publish_roadmap_command import PublishRoadmapCommand
from domain.exceptions.domain_exception import DomainException


class PublishRoadmapHandler:
    """Обработчик команды публикации дорожной карты"""

    def __init__(self, roadmap_repository: RoadmapRepository):
        self._roadmap_repository = roadmap_repository

    def handle(self, command: PublishRoadmapCommand) -> None:
        # 1. Загрузка агрегата
        roadmap = self._roadmap_repository.find_by_id(command.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {command.roadmap_id} not found")

        # 2. Вызов метода агрегата
        roadmap.publish()

        # 3. Сохранение через репозиторий
        self._roadmap_repository.save(roadmap)

        # 4. Публикация доменных событий (если есть)
        events = roadmap.get_events() if hasattr(roadmap, 'get_events') else []
        for event in events:
            pass  # Здесь можно добавить EventDispatcher
        if hasattr(roadmap, 'clear_events'):
            roadmap.clear_events()