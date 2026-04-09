from application.port.out.roadmap_repository import RoadmapRepository
from application.port.out.user_progress_repository import UserProgressRepository
from application.query.get_user_progress_query import GetUserProgressQuery
from application.query.dto.user_progress_dto import UserProgressDto
from domain.exceptions.domain_exception import DomainException


class GetUserProgressHandler:
    """Обработчик запроса на получение прогресса пользователя"""

    def __init__(
        self,
        roadmap_repository: RoadmapRepository,
        user_progress_repository: UserProgressRepository
    ):
        self._roadmap_repository = roadmap_repository
        self._user_progress_repository = user_progress_repository

    def handle(self, query: GetUserProgressQuery) -> UserProgressDto:
        # 1. Загрузка дорожной карты
        roadmap = self._roadmap_repository.find_by_id(query.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {query.roadmap_id} not found")

        # 2. Загрузка прогресса пользователя
        user_progress = self._user_progress_repository.find_by_user_and_roadmap(
            query.user_id, query.roadmap_id
        )

        total_steps = roadmap.step_count
        completed_count = user_progress.completed_count if user_progress else 0
        percentage = (completed_count / total_steps * 100) if total_steps > 0 else 0

        # 3. Формирование DTO
        return UserProgressDto(
            user_id=query.user_id,
            roadmap_id=query.roadmap_id,
            roadmap_title=roadmap.title,
            completed_step_ids=user_progress.completed_step_ids if user_progress else [],
            completed_count=completed_count,
            total_steps=total_steps,
            percentage=round(percentage, 1),
            started_at=user_progress.started_at if user_progress else None,
            completed_at=user_progress.completed_at if user_progress else None,
            pr_links=user_progress.pr_links if user_progress else {},
            is_completed=completed_count == total_steps and total_steps > 0
        )