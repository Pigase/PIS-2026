from application.port.out.roadmap_repository import RoadmapRepository
from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from application.query.dto.roadmap_dto import RoadmapDto, StepDto
from domain.exceptions.domain_exception import DomainException


class GetRoadmapByIdHandler:
    """Обработчик запроса на получение дорожной карты по ID"""

    def __init__(self, roadmap_repository: RoadmapRepository):
        self._roadmap_repository = roadmap_repository

    def handle(self, query: GetRoadmapByIdQuery) -> RoadmapDto:
        # 1. Загрузка агрегата из репозитория
        roadmap = self._roadmap_repository.find_by_id(query.roadmap_id)
        if not roadmap:
            raise DomainException(f"Roadmap {query.roadmap_id} not found")

        # 2. Преобразование шагов в DTO
        steps_dto = []
        for step in roadmap.steps:
            steps_dto.append(StepDto(
                step_id=step.id,
                title=step.title,
                description=step.description,
                order=step.order,
                required_pr=step.required_pr,
                estimated_hours=step.estimated_hours
            ))

        # 3. Маппинг difficulty level
        difficulty_map = {
            "BEGINNER": "beginner",
            "JUNIOR": "junior", 
            "MIDDLE": "middle",
            "SENIOR": "senior"
        }
        difficulty_level = difficulty_map.get(roadmap.difficulty.level.value, "beginner")

        # 4. Возврат DTO
        return RoadmapDto(
            roadmap_id=roadmap.id,
            title=roadmap.title,
            description=roadmap.description,
            difficulty_level=difficulty_level,
            author_id=roadmap._author_id,
            status=roadmap.status,
            steps=steps_dto,
            step_count=roadmap.step_count,
            created_at=roadmap.created_at,
            updated_at=roadmap.updated_at
        )