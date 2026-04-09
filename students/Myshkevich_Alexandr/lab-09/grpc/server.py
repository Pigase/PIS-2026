"""
gRPC Server: Roadmap Service

Предметная область: Roadmaps «Как стать джуном»
"""

import grpc
from concurrent import futures
import time
import sys
import os
import json
from datetime import datetime

# Добавление generated/ в sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generated import roadmap_service_pb2, roadmap_service_pb2_grpc

from infrastructure.config.database import db
from infrastructure.adapter.out.postgres_roadmap_repository import PostgresRoadmapRepository
from infrastructure.adapter.out.console_notification_service import ConsoleNotificationService
from application.service.roadmap_service_impl import RoadmapServiceImpl
from application.command.create_roadmap_command import CreateRoadmapCommand
from application.command.add_step_to_roadmap_command import AddStepToRoadmapCommand
from application.command.publish_roadmap_command import PublishRoadmapCommand
from application.command.complete_step_command import CompleteStepCommand
from application.query.get_roadmap_by_id_query import GetRoadmapByIdQuery
from application.query.list_published_roadmaps_query import ListPublishedRoadmapsQuery
from application.query.get_user_progress_query import GetUserProgressQuery

from application.command.handlers.create_roadmap_handler import CreateRoadmapHandler
from application.command.handlers.add_step_to_roadmap_handler import AddStepToRoadmapHandler
from application.command.handlers.publish_roadmap_handler import PublishRoadmapHandler
from application.command.handlers.archive_roadmap_handler import ArchiveRoadmapHandler
from application.command.handlers.complete_step_handler import CompleteStepHandler
from application.query.handlers.get_roadmap_by_id_handler import GetRoadmapByIdHandler
from application.query.handlers.list_published_roadmaps_handler import ListPublishedRoadmapsHandler
from application.query.handlers.get_user_progress_handler import GetUserProgressHandler
from application.query.handlers.list_roadmaps_by_author_handler import ListRoadmapsByAuthorHandler


class RoadmapServiceServicer(roadmap_service_pb2_grpc.RoadmapServiceServicer):
    """
    gRPC Server: Roadmap Service
    
    Реализует все RPC методы из roadmap_service.proto
    """
    
    def __init__(self):
        # Инициализация репозиториев и сервисов
        self.roadmap_repository = PostgresRoadmapRepository()
        self.notification_service = ConsoleNotificationService()
        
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
            self.notification_service
        )
        
        # Хендлеры запросов
        self.get_roadmap_by_id_handler = GetRoadmapByIdHandler(self.roadmap_repository)
        self.list_published_roadmaps_handler = ListPublishedRoadmapsHandler(self.roadmap_repository)
        self.get_user_progress_handler = GetUserProgressHandler(
            self.roadmap_repository,
            self.roadmap_repository
        )
        self.list_roadmaps_by_author_handler = ListRoadmapsByAuthorHandler(self.roadmap_repository)
    
    def _to_proto_difficulty(self, difficulty):
        """Преобразовать Domain Difficulty в protobuf"""
        difficulty_map = {
            "BEGINNER": "beginner",
            "JUNIOR": "junior",
            "MIDDLE": "middle",
            "SENIOR": "senior"
        }
        return roadmap_service_pb2.Difficulty(
            level=difficulty_map.get(difficulty.level.value, "beginner"),
            estimated_weeks=difficulty.estimated_weeks,
            min_hours_per_week=difficulty.min_hours_per_week,
            total_hours=difficulty.estimated_weeks * difficulty.min_hours_per_week
        )
    
    def _to_proto_step(self, step):
        """Преобразовать Domain Step в protobuf"""
        return roadmap_service_pb2.Step(
            step_id=step.id,
            title=step.title,
            description=step.description,
            order=step.order,
            required_pr=step.required_pr,
            pr_link_template=step.pr_link_template or "",
            estimated_hours=step.estimated_hours
        )
    
    def _to_proto_roadmap(self, roadmap):
        """Преобразовать Domain Roadmap в protobuf"""
        steps = [self._to_proto_step(step) for step in roadmap.steps]
        
        return roadmap_service_pb2.Roadmap(
            roadmap_id=roadmap.id,
            title=roadmap.title,
            description=roadmap.description,
            author_id=roadmap._author_id,
            difficulty=self._to_proto_difficulty(roadmap.difficulty),
            steps=steps,
            status=roadmap.status,
            created_at=int(roadmap.created_at.timestamp()),
            updated_at=int(roadmap.updated_at.timestamp()) if roadmap.updated_at else 0,
            published_at=int(roadmap.updated_at.timestamp()) if roadmap.status == "PUBLISHED" else 0,
            archived_at=0
        )
    
    def _to_proto_progress(self, progress, roadmap_title, total_steps):
        """Преобразовать Domain UserProgress в protobuf"""
        return roadmap_service_pb2.UserProgress(
            user_id=progress.user_id,
            roadmap_id=progress.roadmap_id,
            roadmap_title=roadmap_title,
            completed_step_ids=progress.completed_step_ids,
            completed_count=progress.completed_count,
            total_steps=total_steps,
            percentage=progress.get_progress_percentage(total_steps),
            pr_links=progress.pr_links,
            started_at=int(progress.started_at.timestamp()) if progress.started_at else 0,
            completed_at=int(progress.completed_at.timestamp()) if progress.completed_at else 0,
            is_completed=progress.is_completed(total_steps)
        )
    
    # ========================================
    # Unary RPC: CreateRoadmap
    # ========================================
    
    def CreateRoadmap(self, request, context):
        """
        Unary RPC: Создать дорожную карту
        """
        try:
            command = CreateRoadmapCommand(
                title=request.title,
                description=request.description,
                author_id=request.author_id,
                difficulty_level=request.difficulty_level,
                steps=list(request.step_titles)
            )
            roadmap_id = self.create_roadmap_handler.handle(command)
            
            print(f"✅ Roadmap created: {roadmap_id}")
            
            return roadmap_service_pb2.CreateRoadmapResponse(
                roadmap_id=roadmap_id,
                success=True
            )
        
        except ValueError as e:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(str(e))
            return roadmap_service_pb2.CreateRoadmapResponse(
                success=False,
                error_message=str(e)
            )
        
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return roadmap_service_pb2.CreateRoadmapResponse(
                success=False,
                error_message=str(e)
            )
    
    # ========================================
    # Unary RPC: GetRoadmap
    # ========================================
    
    def GetRoadmap(self, request, context):
        """
        Unary RPC: Получить дорожную карту по ID
        """
        try:
            query = GetRoadmapByIdQuery(roadmap_id=request.roadmap_id)
            roadmap_dto = self.get_roadmap_by_id_handler.handle(query)
            
            if roadmap_dto:
                # Преобразуем DTO в protobuf
                steps = []
                for step in roadmap_dto.steps:
                    steps.append(roadmap_service_pb2.Step(
                        step_id=step.step_id,
                        title=step.title,
                        description=step.description,
                        order=step.order,
                        required_pr=step.required_pr,
                        estimated_hours=step.estimated_hours
                    ))
                
                roadmap = roadmap_service_pb2.Roadmap(
                    roadmap_id=roadmap_dto.roadmap_id,
                    title=roadmap_dto.title,
                    description=roadmap_dto.description,
                    author_id=roadmap_dto.author_id,
                    status=roadmap_dto.status,
                    steps=steps,
                    created_at=int(roadmap_dto.created_at.timestamp())
                )
                
                print(f"📦 Roadmap found: {request.roadmap_id}")
                return roadmap_service_pb2.GetRoadmapResponse(
                    roadmap=roadmap,
                    found=True
                )
            else:
                return roadmap_service_pb2.GetRoadmapResponse(found=False)
        
        except Exception as e:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(str(e))
            return roadmap_service_pb2.GetRoadmapResponse(found=False)
    
    # ========================================
    # Unary RPC: AddStep
    # ========================================
    
    def AddStep(self, request, context):
        """
        Unary RPC: Добавить шаг в карту
        """
        try:
            command = AddStepToRoadmapCommand(
                roadmap_id=request.roadmap_id,
                step_title=request.step_title,
                step_description=request.step_description,
                step_order=request.step_order,
                requires_pr=request.requires_pr
            )
            self.add_step_handler.handle(command)
            
            print(f"✅ Step added to: {request.roadmap_id}")
            
            return roadmap_service_pb2.AddStepResponse(
                success=True
            )
        
        except ValueError as e:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            return roadmap_service_pb2.AddStepResponse(
                success=False,
                error_message=str(e)
            )
        
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            return roadmap_service_pb2.AddStepResponse(
                success=False,
                error_message=str(e)
            )
    
    # ========================================
    # Unary RPC: PublishRoadmap
    # ========================================
    
    def PublishRoadmap(self, request, context):
        """
        Unary RPC: Опубликовать карту
        """
        try:
            command = PublishRoadmapCommand(roadmap_id=request.roadmap_id)
            self.publish_roadmap_handler.handle(command)
            
            print(f"🚀 Roadmap published: {request.roadmap_id}")
            
            return roadmap_service_pb2.PublishRoadmapResponse(success=True)
        
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            return roadmap_service_pb2.PublishRoadmapResponse(
                success=False,
                error_message=str(e)
            )
    
    # ========================================
    # Unary RPC: CompleteStep
    # ========================================
    
    def CompleteStep(self, request, context):
        """
        Unary RPC: Выполнить шаг
        """
        try:
            command = CompleteStepCommand(
                user_id=request.user_id,
                roadmap_id=request.roadmap_id,
                step_id=request.step_id,
                pr_link=request.pr_link if request.pr_link else None
            )
            self.complete_step_handler.handle(command)
            
            # Проверяем, завершена ли карта
            query = GetUserProgressQuery(user_id=request.user_id, roadmap_id=request.roadmap_id)
            progress = self.get_user_progress_handler.handle(query)
            roadmap_completed = progress.is_completed if progress else False
            
            print(f"✅ Step completed: {request.step_id} by {request.user_id}")
            
            return roadmap_service_pb2.CompleteStepResponse(
                success=True,
                roadmap_completed=roadmap_completed
            )
        
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            return roadmap_service_pb2.CompleteStepResponse(
                success=False,
                error_message=str(e)
            )
    
    # ========================================
    # Unary RPC: GetUserProgress
    # ========================================
    
    def GetUserProgress(self, request, context):
        """
        Unary RPC: Получить прогресс пользователя
        """
        try:
            query = GetUserProgressQuery(user_id=request.user_id, roadmap_id=request.roadmap_id)
            result = self.get_user_progress_handler.handle(query)
            
            if result:
                progress = roadmap_service_pb2.UserProgress(
                    user_id=result.user_id,
                    roadmap_id=result.roadmap_id,
                    roadmap_title=result.roadmap_title,
                    completed_step_ids=result.completed_step_ids,
                    completed_count=result.completed_count,
                    total_steps=result.total_steps,
                    percentage=result.percentage,
                    pr_links=result.pr_links,
                    started_at=int(result.started_at.timestamp()) if result.started_at else 0,
                    completed_at=int(result.completed_at.timestamp()) if result.completed_at else 0,
                    is_completed=result.is_completed
                )
                return roadmap_service_pb2.GetUserProgressResponse(
                    progress=progress,
                    found=True
                )
            else:
                return roadmap_service_pb2.GetUserProgressResponse(found=False)
        
        except Exception as e:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            return roadmap_service_pb2.GetUserProgressResponse(found=False)
    
    # ========================================
    # Unary RPC: ListPublishedRoadmaps
    # ========================================
    
    def ListPublishedRoadmaps(self, request, context):
        """
        Unary RPC: Список опубликованных карт
        """
        try:
            query = ListPublishedRoadmapsQuery(
                limit=request.limit if request.limit > 0 else 50,
                offset=request.offset,
                difficulty_level=request.difficulty_level if request.difficulty_level else None
            )
            results = self.list_published_roadmaps_handler.handle(query)
            
            roadmaps = []
            for r in results:
                roadmaps.append(roadmap_service_pb2.Roadmap(
                    roadmap_id=r.roadmap_id,
                    title=r.title,
                    description=r.description,
                    author_id=r.author_id,
                    status=r.status,
                    created_at=int(r.created_at.timestamp())
                ))
            
            print(f"📋 Listing {len(roadmaps)} published roadmaps")
            
            return roadmap_service_pb2.ListPublishedRoadmapsResponse(
                roadmaps=roadmaps,
                total_count=len(roadmaps)
            )
        
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            return roadmap_service_pb2.ListPublishedRoadmapsResponse(total_count=0)
    
    # ========================================
    # Server-side Streaming: StreamProgress
    # ========================================
    
    def StreamProgress(self, request, context):
        """
        Server-side Streaming: Стрим прогресса пользователя
        
        Отправляет обновления прогресса каждые 2 секунды
        """
        print(f"📡 Starting progress stream for user {request.user_id}, roadmap {request.roadmap_id}")
        
        last_completed_count = -1
        
        try:
            while context.is_active():
                # Получаем текущий прогресс
                query = GetUserProgressQuery(user_id=request.user_id, roadmap_id=request.roadmap_id)
                result = self.get_user_progress_handler.handle(query)
                
                if result and result.completed_count != last_completed_count:
                    # Отправляем обновление
                    progress = self._to_proto_progress(
                        result, 
                        result.roadmap_title, 
                        result.total_steps
                    )
                    yield progress
                    last_completed_count = result.completed_count
                    print(f"📤 Progress update: {result.percentage}%")
                
                time.sleep(2)
        
        except Exception as e:
            print(f"❌ Stream error: {e}")


def serve():
    """Запуск gRPC сервера"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    roadmap_service_pb2_grpc.add_RoadmapServiceServicer_to_server(
        RoadmapServiceServicer(), server
    )
    
    server.add_insecure_port('[::]:50051')
    server.start()
    
    print("=" * 50)
    print("🚀 gRPC Server started on port 50051")
    print("📡 Service: Roadmap Service")
    print("=" * 50)
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n⏹️  Stopping server...")
        server.stop(0)


if __name__ == '__main__':
    serve()