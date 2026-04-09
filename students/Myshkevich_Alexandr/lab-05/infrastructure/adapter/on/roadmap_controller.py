"""REST Controller для дорожных карт (без внешних зависимостей)"""

import json
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler


class RoadmapController:
    """REST контроллер для работы с дорожными картами"""

    def __init__(self, roadmap_service):
        self._roadmap_service = roadmap_service

    def handle_request(self, method: str, path: str, body: Optional[Dict] = None) -> tuple:
        """
        Обработка HTTP запроса
        Возвращает: (status_code, response_body)
        """
        parsed = urlparse(path)
        path_parts = parsed.path.strip('/').split('/')

        # POST /api/roadmaps
        if method == "POST" and path == "/api/roadmaps":
            return self._create_roadmap(body)

        # POST /api/roadmaps/{id}/steps
        if method == "POST" and len(path_parts) == 5 and path_parts[0] == "api" and path_parts[1] == "roadmaps" and path_parts[3] == "steps":
            roadmap_id = path_parts[2]
            return self._add_step(roadmap_id, body)

        # POST /api/roadmaps/{id}/publish
        if method == "POST" and len(path_parts) == 4 and path_parts[0] == "api" and path_parts[1] == "roadmaps" and path_parts[3] == "publish":
            roadmap_id = path_parts[2]
            return self._publish_roadmap(roadmap_id)

        # POST /api/roadmaps/{id}/archive
        if method == "POST" and len(path_parts) == 4 and path_parts[0] == "api" and path_parts[1] == "roadmaps" and path_parts[3] == "archive":
            roadmap_id = path_parts[2]
            return self._archive_roadmap(roadmap_id)

        # POST /api/roadmaps/{id}/steps/{step_id}/complete
        if method == "POST" and len(path_parts) == 6 and path_parts[0] == "api" and path_parts[1] == "roadmaps" and path_parts[3] == "steps" and path_parts[5] == "complete":
            roadmap_id = path_parts[2]
            step_id = path_parts[4]
            return self._complete_step(roadmap_id, step_id, body)

        # GET /api/roadmaps/{id}
        if method == "GET" and len(path_parts) == 3 and path_parts[0] == "api" and path_parts[1] == "roadmaps":
            roadmap_id = path_parts[2]
            return self._get_roadmap(roadmap_id)

        # GET /api/roadmaps?limit=10&offset=0&difficulty=beginner
        if method == "GET" and path == "/api/roadmaps":
            params = parse_qs(parsed.query)
            limit = int(params.get('limit', [50])[0])
            offset = int(params.get('offset', [0])[0])
            difficulty = params.get('difficulty_level', [None])[0]
            return self._list_published(limit, offset, difficulty)

        # GET /api/roadmaps/{id}/progress?user_id=xxx
        if method == "GET" and "progress" in path:
            parts = path.split('/')
            roadmap_id = parts[3] if len(parts) > 3 else None
            params = parse_qs(parsed.query)
            user_id = params.get('user_id', [None])[0]
            if roadmap_id and user_id:
                return self._get_progress(roadmap_id, user_id)

        # GET /api/roadmaps/author/{author_id}
        if method == "GET" and len(path_parts) == 4 and path_parts[0] == "api" and path_parts[1] == "roadmaps" and path_parts[2] == "author":
            author_id = path_parts[3]
            params = parse_qs(parsed.query)
            limit = int(params.get('limit', [50])[0])
            offset = int(params.get('offset', [0])[0])
            return self._list_by_author(author_id, limit, offset)

        return 404, {"error": "Not found"}

    def _create_roadmap(self, body: Dict) -> tuple:
        """Создать дорожную карту"""
        try:
            from application.command.create_roadmap_command import CreateRoadmapCommand

            command = CreateRoadmapCommand(
                title=body.get('title', ''),
                description=body.get('description', ''),
                author_id=body.get('author_id', ''),
                difficulty_level=body.get('difficulty_level', 'beginner'),
                steps=body.get('steps', [])
            )
            roadmap_id = self._roadmap_service.create_roadmap(command)
            return 201, {"roadmap_id": roadmap_id, "message": "Roadmap created successfully"}
        except ValueError as e:
            return 400, {"error": str(e)}
        except Exception as e:
            return 409, {"error": str(e)}

    def _add_step(self, roadmap_id: str, body: Dict) -> tuple:
        """Добавить шаг"""
        try:
            from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand

            command = AddStepToRoadmapCommand(
                roadmap_id=roadmap_id,
                step_title=body.get('step_title', ''),
                step_description=body.get('step_description', ''),
                step_order=body.get('step_order', 0),
                requires_pr=body.get('requires_pr', False)
            )
            self._roadmap_service.add_step_to_roadmap(command)
            return 200, {"message": "Step added successfully"}
        except ValueError as e:
            return 400, {"error": str(e)}
        except Exception as e:
            return 409, {"error": str(e)}

    def _publish_roadmap(self, roadmap_id: str) -> tuple:
        """Опубликовать карту"""
        try:
            from application.command.publish_roadmap_command import PublishRoadmapCommand

            command = PublishRoadmapCommand(roadmap_id=roadmap_id)
            self._roadmap_service.publish_roadmap(command)
            return 200, {"message": "Roadmap published successfully"}
        except ValueError as e:
            return 400, {"error": str(e)}
        except Exception as e:
            return 409, {"error": str(e)}

    def _archive_roadmap(self, roadmap_id: str) -> tuple:
        """Архивировать карту"""
        try:
            from application.command.archive_roadmap_command import ArchiveRoadmapCommand

            command = ArchiveRoadmapCommand(roadmap_id=roadmap_id)
            self._roadmap_service.archive_roadmap(command)
            return 200, {"message": "Roadmap archived successfully"}
        except ValueError as e:
            return 400, {"error": str(e)}
        except Exception as e:
            return 409, {"error": str(e)}

    def _complete_step(self, roadmap_id: str, step_id: str, body: Dict) -> tuple:
        """Выполнить шаг"""
        try:
            from application.command.complete_step_command import CompleteStepCommand

            command = CompleteStepCommand(
                user_id=body.get('user_id', ''),
                roadmap_id=roadmap_id,
                step_id=step_id,
                pr_link=body.get('pr_link')
            )
            self._roadmap_service.complete_step(command)
            return 200, {"message": "Step completed successfully"}
        except ValueError as e:
            return 400, {"error": str(e)}
        except Exception as e:
            return 409, {"error": str(e)}

    def _get_roadmap(self, roadmap_id: str) -> tuple:
        """Получить карту по ID"""
        try:
            from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery

            query = GetRoadmapByIdQuery(roadmap_id=roadmap_id)
            result = self._roadmap_service.get_roadmap_by_id(query)
            return 200, {
                "roadmap_id": result.roadmap_id,
                "title": result.title,
                "description": result.description,
                "difficulty_level": result.difficulty_level,
                "author_id": result.author_id,
                "status": result.status,
                "step_count": result.step_count,
                "created_at": result.created_at.isoformat() if hasattr(result.created_at, 'isoformat') else str(result.created_at),
                "updated_at": result.updated_at.isoformat() if hasattr(result.updated_at, 'isoformat') and result.updated_at else None
            }
        except Exception as e:
            return 404, {"error": str(e)}

    def _list_published(self, limit: int, offset: int, difficulty: Optional[str]) -> tuple:
        """Список опубликованных карт"""
        try:
            from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery

            query = ListPublishedRoadmapsQuery(
                limit=limit,
                offset=offset,
                difficulty_level=difficulty
            )
            results = self._roadmap_service.list_published_roadmaps(query)
            return 200, [
                {
                    "roadmap_id": r.roadmap_id,
                    "title": r.title,
                    "description": r.description,
                    "difficulty_level": r.difficulty_level,
                    "author_id": r.author_id,
                    "step_count": r.step_count,
                    "status": r.status,
                    "created_at": r.created_at.isoformat() if hasattr(r.created_at, 'isoformat') else str(r.created_at)
                }
                for r in results
            ]
        except Exception as e:
            return 400, {"error": str(e)}

    def _get_progress(self, roadmap_id: str, user_id: str) -> tuple:
        """Получить прогресс пользователя"""
        try:
            from application.query.get_user_progress_query import GetUserProgressQuery

            query = GetUserProgressQuery(user_id=user_id, roadmap_id=roadmap_id)
            result = self._roadmap_service.get_user_progress(query)
            return 200, {
                "user_id": result.user_id,
                "roadmap_id": result.roadmap_id,
                "roadmap_title": result.roadmap_title,
                "completed_count": result.completed_count,
                "total_steps": result.total_steps,
                "percentage": result.percentage,
                "is_completed": result.is_completed,
                "started_at": result.started_at.isoformat() if hasattr(result.started_at, 'isoformat') else str(result.started_at),
                "completed_at": result.completed_at.isoformat() if hasattr(result.completed_at, 'isoformat') and result.completed_at else None
            }
        except Exception as e:
            return 404, {"error": str(e)}

    def _list_by_author(self, author_id: str, limit: int, offset: int) -> tuple:
        """Список карт автора"""
        try:
            from application.query.list_roadmaps_by_author_query import ListRoadmapsByAuthorQuery

            query = ListRoadmapsByAuthorQuery(
                author_id=author_id,
                limit=limit,
                offset=offset
            )
            results = self._roadmap_service.list_roadmaps_by_author(query)
            return 200, [
                {
                    "roadmap_id": r.roadmap_id,
                    "title": r.title,
                    "description": r.description,
                    "difficulty_level": r.difficulty_level,
                    "author_id": r.author_id,
                    "step_count": r.step_count,
                    "status": r.status,
                    "created_at": r.created_at.isoformat() if hasattr(r.created_at, 'isoformat') else str(r.created_at)
                }
                for r in results
            ]
        except Exception as e:
            return 400, {"error": str(e)}