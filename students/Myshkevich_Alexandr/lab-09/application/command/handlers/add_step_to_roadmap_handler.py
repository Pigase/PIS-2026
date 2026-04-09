from domain.models.step import Step
from application.port.out.roadmap_repository import RoadmapRepository
from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand
from domain.exceptions.domain_exception import DomainException
import uuid


class AddStepToRoadmapHandler:
    """Обработчик команды добавления шага в дорожную карту"""

    def __init__(self, roadmap_repository: RoadmapRepository):
        self._roadmap_repository = roadmap_repository

    def handle(self, command: AddStepToRoadmapCommand) -> None:
        # 1. Загрузка агрегата
        roadmap = self._roadmap_repository.find_by_id(command.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {command.roadmap_id} not found")

        # 2. Создание шага
        step = Step(
            step_id=f"ST-{uuid.uuid4().hex[:6].upper()}",
            title=command.step_title,
            description=command.step_description,
            order=command.step_order
        )

        # 3. Добавление шага в агрегат
        if command.requires_pr:
            step.require_pr()

        roadmap.add_step(step)

        # 4. Сохранение через репозиторий
        self._roadmap_repository.save(roadmap)

        # 5. Публикация доменных событий
        events = roadmap.get_events()
        for event in events:
            pass
        roadmap.clear_events()