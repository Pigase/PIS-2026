from application.port.out.roadmap_repository import RoadmapRepository
from application.port.out.user_progress_repository import UserProgressRepository
from application.port.out.notification_service import NotificationService
from application.command.complete_step_command import CompleteStepCommand
from domain.exceptions.domain_exception import DomainException


class CompleteStepHandler:
    """Обработчик команды выполнения шага пользователем"""

    def __init__(
        self,
        roadmap_repository: RoadmapRepository,
        user_progress_repository: UserProgressRepository,
        notification_service: NotificationService,
        rabbitmq_publisher=None  # Добавляем параметр
    ):
        self._roadmap_repository = roadmap_repository
        self._user_progress_repository = user_progress_repository
        self._notification_service = notification_service
        self._rabbitmq_publisher = rabbitmq_publisher  # Сохраняем

    def handle(self, command: CompleteStepCommand) -> None:
        # 1. Загрузка агрегата
        roadmap = self._roadmap_repository.find_by_id(command.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {command.roadmap_id} not found")

        # 2. Найти нужный шаг
        step = None
        for s in roadmap.steps:
            if s.id == command.step_id:
                step = s
                break
        if not step:
            raise DomainException(f"Step {command.step_id} not found in roadmap")

        # 3. Поиск или создание прогресса пользователя
        user_progress = self._user_progress_repository.find_by_user_and_roadmap(
            command.user_id, command.roadmap_id
        )
        if not user_progress:
            from domain.models.user_progress import UserProgress
            user_progress = UserProgress(command.user_id, command.roadmap_id)

        # 4. Выполнение шага
        user_progress.complete_step(command.step_id, command.pr_link)

        # 5. Сохранение прогресса
        self._user_progress_repository.save_progress(user_progress)

        # 6. Отправка уведомления о выполнении шага
        self._notification_service.send_step_completed(
            user_id=command.user_id,
            step_title=step.title
        )

        # 7. Публикация события в RabbitMQ (если publisher передан)
        if self._rabbitmq_publisher:
            self._rabbitmq_publisher.publish_step_completed(
                user_id=command.user_id,
                roadmap_id=command.roadmap_id,
                step_id=command.step_id,
                step_title=step.title
            )

        # 8. Если карта завершена - дополнительное уведомление и событие
        if user_progress.is_completed(len(roadmap.steps)):
            self._notification_service.send_roadmap_completed(
                user_id=command.user_id,
                roadmap_title=roadmap.title
            )
            if self._rabbitmq_publisher:
                self._rabbitmq_publisher.publish_roadmap_completed(
                    user_id=command.user_id,
                    roadmap_id=command.roadmap_id,
                    roadmap_title=roadmap.title
                )