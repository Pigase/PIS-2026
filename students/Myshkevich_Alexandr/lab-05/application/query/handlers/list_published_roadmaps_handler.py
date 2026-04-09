from typing import List
from application.port.out.roadmap_repository import RoadmapRepository
from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery
from application.query.dto.roadmap_list_item_dto import RoadmapListItemDto


class ListPublishedRoadmapsHandler:
    """Обработчик запроса на получение списка опубликованных дорожных карт"""

    def __init__(self, roadmap_repository: RoadmapRepository):
        self._roadmap_repository = roadmap_repository

    def handle(self, query: ListPublishedRoadmapsQuery) -> List[RoadmapListItemDto]:
        # 1. Получение данных из репозитория
        roadmaps = self._roadmap_repository.find_published(
            limit=query.limit,
            offset=query.offset,
            difficulty_level=query.difficulty_level
        )

        # 2. Преобразование в DTO
        result = []
        for roadmap in roadmaps:
            difficulty_map = {
                "BEGINNER": "beginner",
                "JUNIOR": "junior",
                "MIDDLE": "middle",
                "SENIOR": "senior"
            }
            result.append(RoadmapListItemDto(
                roadmap_id=roadmap.id,
                title=roadmap.title,
                description=roadmap.description,
                difficulty_level=difficulty_map.get(roadmap.difficulty.level.value, "beginner"),
                author_id=roadmap._author_id,
                step_count=roadmap.step_count,
                status=roadmap.status,
                created_at=roadmap.created_at
            ))

        return result