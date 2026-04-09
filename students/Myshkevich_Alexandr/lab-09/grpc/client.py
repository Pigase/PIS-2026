"""
gRPC Client: Roadmap Service

Предметная область: Roadmaps «Как стать джуном»
"""

import grpc
import sys
import os
import time

# Добавление generated/ в sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generated import roadmap_service_pb2, roadmap_service_pb2_grpc


def create_roadmap(stub):
    """
    Unary RPC: Создать дорожную карту
    
    Args:
        stub: RoadmapServiceStub
    
    Returns:
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print("CreateRoadmap")
    print("=" * 50)
    
    request = roadmap_service_pb2.CreateRoadmapRequest(
        title="Как стать джуном",
        description="Путь от новичка до первого пулл-реквеста",
        author_id="AUTHOR-001",
        difficulty_level="beginner",
        step_titles=["Git основы", "Python", "Первый PR"]
    )
    
    response = stub.CreateRoadmap(request)
    
    if response.success:
        print(f"✅ Roadmap created: {response.roadmap_id}")
        return response.roadmap_id
    else:
        print(f"❌ Error: {response.error_message}")
        return None


def get_roadmap(stub, roadmap_id):
    """
    Unary RPC: Получить дорожную карту по ID
    
    Args:
        stub: RoadmapServiceStub
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print(f"GetRoadmap({roadmap_id})")
    print("=" * 50)
    
    request = roadmap_service_pb2.GetRoadmapRequest(roadmap_id=roadmap_id)
    
    try:
        response = stub.GetRoadmap(request)
        
        if response.found:
            roadmap = response.roadmap
            print(f"📦 Roadmap ID: {roadmap.roadmap_id}")
            print(f"   Title: {roadmap.title}")
            print(f"   Description: {roadmap.description}")
            print(f"   Author: {roadmap.author_id}")
            print(f"   Status: {roadmap.status}")
            print(f"   Steps count: {len(roadmap.steps)}")
            print(f"   Created at: {roadmap.created_at}")
        else:
            print("❌ Roadmap not found")
    
    except grpc.RpcError as e:
        print(f"❌ RPC Error: {e.code()} - {e.details()}")


def add_step(stub, roadmap_id):
    """
    Unary RPC: Добавить шаг в карту
    
    Args:
        stub: RoadmapServiceStub
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print("AddStep")
    print("=" * 50)
    
    request = roadmap_service_pb2.AddStepRequest(
        roadmap_id=roadmap_id,
        step_title="Оформление резюме",
        step_description="Подготовить CV для первой работы",
        step_order=4,
        requires_pr=False
    )
    
    response = stub.AddStep(request)
    
    if response.success:
        print(f"✅ Step added to roadmap: {roadmap_id}")
        if response.step_id:
            print(f"   Step ID: {response.step_id}")
    else:
        print(f"❌ Error: {response.error_message}")


def publish_roadmap(stub, roadmap_id):
    """
    Unary RPC: Опубликовать карту
    
    Args:
        stub: RoadmapServiceStub
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print("PublishRoadmap")
    print("=" * 50)
    
    request = roadmap_service_pb2.PublishRoadmapRequest(roadmap_id=roadmap_id)
    
    response = stub.PublishRoadmap(request)
    
    if response.success:
        print(f"🚀 Roadmap published: {roadmap_id}")
    else:
        print(f"❌ Error: {response.error_message}")


def complete_step(stub, user_id, roadmap_id, step_id, pr_link=None):
    """
    Unary RPC: Выполнить шаг
    
    Args:
        stub: RoadmapServiceStub
        user_id: str
        roadmap_id: str
        step_id: str
        pr_link: str (опционально)
    """
    print("\n" + "=" * 50)
    print("CompleteStep")
    print("=" * 50)
    
    request = roadmap_service_pb2.CompleteStepRequest(
        user_id=user_id,
        roadmap_id=roadmap_id,
        step_id=step_id,
        pr_link=pr_link or ""
    )
    
    response = stub.CompleteStep(request)
    
    if response.success:
        print(f"✅ Step completed: {step_id}")
        if response.roadmap_completed:
            print("🎉 CONGRATULATIONS! You completed the entire roadmap!")
    else:
        print(f"❌ Error: {response.error_message}")


def get_user_progress(stub, user_id, roadmap_id):
    """
    Unary RPC: Получить прогресс пользователя
    
    Args:
        stub: RoadmapServiceStub
        user_id: str
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print(f"GetUserProgress (user={user_id}, roadmap={roadmap_id})")
    print("=" * 50)
    
    request = roadmap_service_pb2.GetUserProgressRequest(
        user_id=user_id,
        roadmap_id=roadmap_id
    )
    
    response = stub.GetUserProgress(request)
    
    if response.found:
        progress = response.progress
        print(f"📊 Progress: {progress.percentage}%")
        print(f"   Completed steps: {progress.completed_count}/{progress.total_steps}")
        print(f"   Started at: {progress.started_at}")
        if progress.completed_at:
            print(f"   Completed at: {progress.completed_at}")
        print(f"   Is completed: {progress.is_completed}")
        
        if progress.pr_links:
            print("   PR links:")
            for step_id, link in progress.pr_links.items():
                print(f"     - {step_id}: {link}")
    else:
        print("❌ Progress not found")


def list_published_roadmaps(stub, limit=10, offset=0, difficulty_level=None):
    """
    Unary RPC: Список опубликованных карт
    
    Args:
        stub: RoadmapServiceStub
        limit: int
        offset: int
        difficulty_level: str (опционально)
    """
    print("\n" + "=" * 50)
    print(f"ListPublishedRoadmaps (limit={limit}, offset={offset}, difficulty={difficulty_level or 'ALL'})")
    print("=" * 50)
    
    request = roadmap_service_pb2.ListPublishedRoadmapsRequest(
        limit=limit,
        offset=offset,
        difficulty_level=difficulty_level or ""
    )
    
    response = stub.ListPublishedRoadmaps(request)
    
    print(f"📋 Found {response.total_count} published roadmaps:")
    for roadmap in response.roadmaps:
        print(f"  → {roadmap.roadmap_id}: {roadmap.title} ({roadmap.status})")


def stream_progress(stub, user_id, roadmap_id):
    """
    Server-side Streaming: Стрим прогресса пользователя (real-time)
    
    Args:
        stub: RoadmapServiceStub
        user_id: str
        roadmap_id: str
    """
    print("\n" + "=" * 50)
    print(f"StreamProgress (user={user_id}, roadmap={roadmap_id})")
    print("=" * 50)
    
    request = roadmap_service_pb2.StreamProgressRequest(
        user_id=user_id,
        roadmap_id=roadmap_id
    )
    
    print("📡 Streaming progress updates (press Ctrl+C to stop)...")
    
    try:
        for progress in stub.StreamProgress(request):
            print(f"\n📊 Progress update: {progress.percentage}%")
            print(f"   Completed: {progress.completed_count}/{progress.total_steps}")
            if progress.is_completed:
                print("🎉 ROADMAP COMPLETED!")
    
    except KeyboardInterrupt:
        print("\n⏹️  Stopped streaming")
    
    except grpc.RpcError as e:
        print(f"❌ RPC Error: {e.code()} - {e.details()}")


def run():
    """Основная логика клиента"""
    # Подключение к серверу
    with grpc.insecure_channel('localhost:50051') as channel:
        stub = roadmap_service_pb2_grpc.RoadmapServiceStub(channel)
        
        # 1. Создание дорожной карты
        roadmap_id = create_roadmap(stub)
        
        if not roadmap_id:
            print("Failed to create roadmap. Exiting.")
            return
        
        # 2. Получение карты
        get_roadmap(stub, roadmap_id)
        
        # 3. Добавление шага
        add_step(stub, roadmap_id)
        
        # 4. Публикация карты
        publish_roadmap(stub, roadmap_id)
        
        # 5. Получение обновлённой карты
        get_roadmap(stub, roadmap_id)
        
        # 6. Получение ID первого шага
        response = stub.GetRoadmap(roadmap_service_pb2.GetRoadmapRequest(roadmap_id=roadmap_id))
        if response.found and response.roadmap.steps:
            first_step_id = response.roadmap.steps[0].step_id
            
            # 7. Выполнение шага
            complete_step(stub, "USER-001", roadmap_id, first_step_id)
            
            # 8. Получение прогресса
            get_user_progress(stub, "USER-001", roadmap_id)
        
        # 9. Список опубликованных карт
        list_published_roadmaps(stub, limit=10, offset=0)
        
        # 10. Стрим прогресса (опционально, раскомментировать для тестирования)
        # stream_progress(stub, "USER-001", roadmap_id)


if __name__ == '__main__':
    run()