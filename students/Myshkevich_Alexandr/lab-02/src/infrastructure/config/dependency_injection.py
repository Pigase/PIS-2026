from infrastructure.adapter.out.in_memory_roadmap_repository import InMemoryRoadmapRepository
from infrastructure.adapter.out.console_notification_service import ConsoleNotificationService
from application.service.roadmap_service import RoadmapService

class DependencyContainer:
    """Конфигурация DI: связывание портов и адаптеров"""
    
    def __init__(self):
        # Создаём исходящие адаптеры
        self.roadmap_repository = InMemoryRoadmapRepository()
        self.notification_service = ConsoleNotificationService()
        
        # Создаём application service с инжекцией зависимостей
        self.roadmap_service = RoadmapService(
            repository=self.roadmap_repository,
            notification_service=self.notification_service
        )
    
    def get_roadmap_service(self):
        return self.roadmap_service