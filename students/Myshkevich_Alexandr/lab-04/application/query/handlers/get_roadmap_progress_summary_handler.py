from typing import Dict, Any
from application.port.out.roadmap_repository import RoadmapRepository
from application.port.out.user_progress_repository import UserProgressRepository
from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from domain.exceptions.domain_exception import DomainException


class GetRoadmapProgressSummaryHandler:
    """Обработчик запроса на получение сводки прогресса по дорожной карте"""

    def __init__(
        self,
        roadmap_repository: RoadmapRepository,
        user_progress_repository: UserProgressRepository
    ):
        self._roadmap_repository = roadmap_repository
        self._user_progress_repository = user_progress_repository

    def handle(self, query: GetRoadmapByIdQuery) -> Dict[str, Any]:
        # 1. Загрузка дорожной карты
        roadmap = self._roadmap_repository.find_by_id(query.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {query.roadmap_id} not found")

        # 2. Получение всех прогрессов по карте (метод нужно добавить в репозиторий)
        # Заглушка - в реальности будет вызов репозитория
        all_progresses = []  # self._user_progress_repository.find_by_roadmap(query.roadmap_id)

        # 3. Расчёт статистики
        total_users = len(all_progresses)
        if total_users == 0:
            avg_percentage = 0.0
            completed_count = 0
        else:
            total_percentage = sum(p.get_progress_percentage(roadmap.step_count) for p in all_progresses)
            avg_percentage = round(total_percentage / total_users, 1)
            completed_count = sum(1 for p in all_progresses if p.is_completed(roadmap.step_count))

        # 4. Возврат сводки
        return {
            "roadmap_id": roadmap.id,
            "roadmap_title": roadmap.title,
            "total_steps": roadmap.step_count,
            "total_users_started": total_users,
            "users_completed": completed_count,
            "average_progress_percentage": avg_percentage,
            "completion_rate": round((completed_count / total_users * 100), 1) if total_users > 0 else 0
        }