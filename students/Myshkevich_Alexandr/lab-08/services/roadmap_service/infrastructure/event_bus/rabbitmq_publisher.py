"""
RabbitMQ Publisher: Публикация событий из Roadmap Service

Предметная область: Roadmaps «Как стать джуном»
"""

import json
from datetime import datetime
from typing import Dict, Any


class RabbitMQPublisher:
    """
    Publisher для RabbitMQ (заглушка для лабораторной работы)
    
    Паттерн: Event Bus
    Ответственность: Публикация доменных событий в RabbitMQ
    """
    
    def __init__(self, host: str = 'rabbitmq', port: int = 5672, 
                 username: str = 'admin', password: str = 'password'):
        """
        Инициализация подключения к RabbitMQ (заглушка)
        """
        print(f"⚠️ RabbitMQ Publisher stub initialized (no actual connection)")
        self.host = host
        self.port = port
    
    def publish_step_completed(self, user_id: str, roadmap_id: str, step_id: str, step_title: str):
        """
        Публикация события выполнения шага
        
        Событие: StepCompleted → Notification Service
        """
        payload = {
            "event_type": "StepCompleted",
            "user_id": user_id,
            "roadmap_id": roadmap_id,
            "step_id": step_id,
            "step_title": step_title,
            "occurred_at": datetime.now().isoformat()
        }
        self._publish("step.completed", payload)
        print(f"📤 [STUB] Event published: StepCompleted - user={user_id}, step={step_title}")
    
    def publish_roadmap_completed(self, user_id: str, roadmap_id: str, roadmap_title: str):
        """
        Публикация события завершения дорожной карты
        
        Событие: RoadmapCompleted → Notification Service
        """
        payload = {
            "event_type": "RoadmapCompleted",
            "user_id": user_id,
            "roadmap_id": roadmap_id,
            "roadmap_title": roadmap_title,
            "occurred_at": datetime.now().isoformat()
        }
        self._publish("roadmap.completed", payload)
        print(f"📤 [STUB] Event published: RoadmapCompleted - user={user_id}, roadmap={roadmap_title}")
    
    def publish_roadmap_created(self, roadmap_id: str, title: str, author_id: str):
        """
        Публикация события создания дорожной карты
        """
        payload = {
            "event_type": "RoadmapCreated",
            "roadmap_id": roadmap_id,
            "title": title,
            "author_id": author_id,
            "occurred_at": datetime.now().isoformat()
        }
        self._publish("roadmap.created", payload)
        print(f"📤 [STUB] Event published: RoadmapCreated - {roadmap_id}")
    
    def publish_roadmap_published(self, roadmap_id: str, title: str):
        """
        Публикация события публикации дорожной карты
        """
        payload = {
            "event_type": "RoadmapPublished",
            "roadmap_id": roadmap_id,
            "title": title,
            "occurred_at": datetime.now().isoformat()
        }
        self._publish("roadmap.published", payload)
        print(f"📤 [STUB] Event published: RoadmapPublished - {roadmap_id}")
    
    def _publish(self, routing_key: str, payload: Dict[str, Any]):
        """
        Внутренний метод публикации события (заглушка)
        """
        # В реальном коде здесь была бы отправка в RabbitMQ
        pass
    
    def close(self):
        """Закрыть соединение"""
        print("🔌 [STUB] RabbitMQ connection closed")


# === Пример использования ===

if __name__ == "__main__":
    # Инициализация publisher
    publisher = RabbitMQPublisher(host='localhost')
    
    # Публикация событий
    publisher.publish_step_completed(
        user_id="USER-001",
        roadmap_id="RM-001",
        step_id="ST-001",
        step_title="Git основы"
    )
    
    publisher.publish_roadmap_completed(
        user_id="USER-001",
        roadmap_id="RM-001",
        roadmap_title="Как стать джуном"
    )
    
    publisher.publish_roadmap_published(
        roadmap_id="RM-002",
        title="Как стать мидлом"
    )
    
    publisher.close()