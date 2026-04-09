from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from application.port.out.roadmap_repository import RoadmapRepository
from application.port.out.notification_service import NotificationService
from application.command.create_roadmap_command import CreateRoadmapCommand
import uuid


class CreateRoadmapHandler:
    """Обработчик команды создания дорожной карты"""

    def __init__(
        self,
        roadmap_repository: RoadmapRepository,
        notification_service: NotificationService
    ):
        self._roadmap_repository = roadmap_repository
        self._notification_service = notification_service

    def handle(self, command: CreateRoadmapCommand) -> str:
        # 1. Валидация входных данных
        if not command.title.strip():
            raise ValueError("Title cannot be empty")
        if not command.description.strip():
            raise ValueError("Description cannot be empty")
        if len(command.steps) < 1:
            raise ValueError("Roadmap must have at least 1 step")
        if len(command.steps) > Roadmap.MAX_STEPS:
            raise ValueError(f"Too many steps. Max {Roadmap.MAX_STEPS}")

        # 2. Маппинг difficulty level
        difficulty_map = {
            "beginner": DifficultyLevel.BEGINNER,
            "junior": DifficultyLevel.JUNIOR,
            "middle": DifficultyLevel.MIDDLE,
            "senior": DifficultyLevel.SENIOR,
        }
        difficulty = RoadmapDifficulty(
            level=difficulty_map[command.difficulty_level],
            estimated_weeks=4,
            min_hours_per_week=5
        )

        # 3. Создание агрегата
        roadmap_id = f"RM-{uuid.uuid4().hex[:8].upper()}"
        roadmap = Roadmap(
            roadmap_id=roadmap_id,
            title=command.title,
            description=command.description,
            difficulty=difficulty,
            author_id=command.author_id
        )

        # 4. Добавление шагов в агрегат
        for idx, step_title in enumerate(command.steps, start=1):
            step = Step(
                step_id=f"ST-{uuid.uuid4().hex[:6].upper()}",
                title=step_title,
                description=f"Complete: {step_title}",
                order=idx
            )
            roadmap.add_step(step)

        # 5. Сохранение через репозиторий
        self._roadmap_repository.save(roadmap)

        # 6. Публикация доменных событий (после сохранения)
        events = roadmap.get_events()
        for event in events:
            # Здесь можно добавить EventDispatcher
            pass
        roadmap.clear_events()

        # 7. Отправка уведомления
        self._notification_service.send_step_completed(
            user_id=command.author_id,
            step_title=f"Roadmap created: {command.title}"
        )

        return roadmap_id