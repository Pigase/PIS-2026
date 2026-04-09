"""
Тесты для gRPC сервера Roadmap Service
"""

import pytest
import grpc
import threading
import time
import sys
import os
from concurrent.futures import ThreadPoolExecutor  # Добавь это

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generated import roadmap_service_pb2, roadmap_service_pb2_grpc


# Простая заглушка сервера для тестов
class RoadmapServiceServicer(roadmap_service_pb2_grpc.RoadmapServiceServicer):
    def __init__(self):
        self.roadmaps = {}
        self.counter = 1

    def CreateRoadmap(self, request, context):
        roadmap_id = f"RM-{self.counter:04d}"
        self.counter += 1
        self.roadmaps[roadmap_id] = request
        return roadmap_service_pb2.CreateRoadmapResponse(
            roadmap_id=roadmap_id,
            success=True
        )

    def GetRoadmap(self, request, context):
        roadmap = self.roadmaps.get(request.roadmap_id)
        if roadmap:
            return roadmap_service_pb2.GetRoadmapResponse(
                found=True
            )
        return roadmap_service_pb2.GetRoadmapResponse(found=False)

    def AddStep(self, request, context):
        return roadmap_service_pb2.AddStepResponse(success=True)

    def PublishRoadmap(self, request, context):
        return roadmap_service_pb2.PublishRoadmapResponse(success=True)

    def CompleteStep(self, request, context):
        return roadmap_service_pb2.CompleteStepResponse(success=True)

    def GetUserProgress(self, request, context):
        progress = roadmap_service_pb2.UserProgress(
            user_id=request.user_id,
            roadmap_id=request.roadmap_id,
            roadmap_title="Тестовая карта",
            completed_count=1,
            total_steps=2,
            percentage=50.0,
            is_completed=False
        )
        return roadmap_service_pb2.GetUserProgressResponse(
            progress=progress,
            found=True
        )

    def ListPublishedRoadmaps(self, request, context):
        return roadmap_service_pb2.ListPublishedRoadmapsResponse(total_count=0)

    def StreamProgress(self, request, context):
        for i in range(3):
            progress = roadmap_service_pb2.UserProgress(
                user_id=request.user_id,
                roadmap_id=request.roadmap_id,
                roadmap_title="Тестовая карта",
                completed_count=i+1,
                total_steps=3,
                percentage=(i+1)*33.3,
                is_completed=(i+1)==3
            )
            yield progress
            time.sleep(0.5)


def serve_test(port=50052):
    server = grpc.server(ThreadPoolExecutor(max_workers=10))  # Исправлено
    roadmap_service_pb2_grpc.add_RoadmapServiceServicer_to_server(
        RoadmapServiceServicer(), server
    )
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    return server


class TestRoadmapGRPC:
    """Тесты gRPC сервера"""

    @classmethod
    def setup_class(cls):
        """Запуск gRPC сервера перед тестами"""
        cls.server = serve_test(50052)
        time.sleep(1)

    @classmethod
    def teardown_class(cls):
        """Остановка сервера после тестов"""
        cls.server.stop(0)

    def setup_method(self):
        """Подключение к серверу перед каждым тестом"""
        self.channel = grpc.insecure_channel('localhost:50052')
        self.stub = roadmap_service_pb2_grpc.RoadmapServiceStub(self.channel)

    def teardown_method(self):
        """Закрытие соединения после каждого теста"""
        self.channel.close()

    def test_create_roadmap(self):
        request = roadmap_service_pb2.CreateRoadmapRequest(
            title="Тестовая карта",
            description="Описание",
            author_id="TEST-AUTHOR",
            difficulty_level="beginner",
            step_titles=["Шаг 1", "Шаг 2"]
        )
        response = self.stub.CreateRoadmap(request)
        
        assert response.success == True
        assert response.roadmap_id.startswith("RM-")

    def test_get_roadmap_not_found(self):
        request = roadmap_service_pb2.GetRoadmapRequest(roadmap_id="RM-NOT-EXIST")
        response = self.stub.GetRoadmap(request)
        assert response.found == False

    def test_add_step(self):
        request = roadmap_service_pb2.AddStepRequest(
            roadmap_id="RM-001",
            step_title="Новый шаг",
            step_description="Описание",
            step_order=1,
            requires_pr=False
        )
        response = self.stub.AddStep(request)
        assert response.success == True

    def test_publish_roadmap(self):
        request = roadmap_service_pb2.PublishRoadmapRequest(roadmap_id="RM-001")
        response = self.stub.PublishRoadmap(request)
        assert response.success == True

    def test_complete_step(self):
        request = roadmap_service_pb2.CompleteStepRequest(
            user_id="TEST-USER",
            roadmap_id="RM-001",
            step_id="ST-001"
        )
        response = self.stub.CompleteStep(request)
        assert response.success == True

    def test_get_user_progress(self):
        request = roadmap_service_pb2.GetUserProgressRequest(
            user_id="TEST-USER",
            roadmap_id="RM-001"
        )
        response = self.stub.GetUserProgress(request)
        assert response.found == True
        assert response.progress.percentage == 50.0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])