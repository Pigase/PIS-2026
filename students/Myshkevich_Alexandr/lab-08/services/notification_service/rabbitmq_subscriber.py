"""
RabbitMQ Subscriber: Подписка на события для Notification Service

Предметная область: Roadmaps «Как стать джуном»
"""

import json
from typing import Callable, Dict, Any
from datetime import datetime


class RabbitMQSubscriber:
    """
    Subscriber для RabbitMQ
    
    Паттерн: Event Bus / Observer
    Ответственность: Подписка на события из Roadmap Service
    """
    
    def __init__(self, host: str = 'rabbitmq', port: int = 5672,
                 username: str = 'admin', password: str = 'password',
                 queue_name: str = 'notification_service_queue'):
        """
        Инициализация подключения к RabbitMQ
        """
        # Для лабораторной работы - заглушка без реального подключения
        print(f"⚠️ RabbitMQ Subscriber stub initialized")
        self.queue_name = queue_name
        self.handlers: Dict[str, Callable] = {}
    
    def subscribe(self, event_type: str, routing_key: str = None):
        """
        Подписаться на тип события (декоратор)
        """
        if routing_key is None:
            routing_key = event_type
        
        def decorator(handler: Callable):
            self.handlers[event_type] = handler
            return handler
        
        return decorator
    
    def start_consuming(self):
        """
        Начать прослушивание событий (заглушка - просто выводит сообщение)
        """
        print(f"📥 Listening for events (stub mode)...")
        print(f"   Queue: {self.queue_name}")
        print(f"   Registered handlers: {list(self.handlers.keys())}")
    
    def process_event(self, event_type: str, payload: dict):
        """
        Обработка события (для ручного тестирования)
        """
        handler = self.handlers.get(event_type)
        if handler:
            handler(payload)
        else:
            print(f"⚠️ No handler for event: {event_type}")
    
    def close(self):
        """Закрыть соединение"""
        print("🔌 RabbitMQ connection closed (stub)")


# === Пример использования ===

if __name__ == "__main__":
    # Инициализация subscriber
    subscriber = RabbitMQSubscriber(
        host='localhost',
        queue_name='notification_service_queue'
    )
    
    # Подписка на событие "StepCompleted"
    @subscriber.subscribe("StepCompleted")
    def on_step_completed(payload: dict):
        user_id = payload.get("user_id")
        step_title = payload.get("step_title")
        roadmap_id = payload.get("roadmap_id")
        
        print(f"\n📧 [УВЕДОМЛЕНИЕ] Пользователю {user_id}")
        print(f"   Поздравляем! Вы выполнили шаг: {step_title}")
        print(f"   Дорожная карта: {roadmap_id}")
    
    # Подписка на событие "RoadmapCompleted"
    @subscriber.subscribe("RoadmapCompleted")
    def on_roadmap_completed(payload: dict):
        user_id = payload.get("user_id")
        roadmap_title = payload.get("roadmap_title")
        
        print(f"\n🎉 [УВЕДОМЛЕНИЕ] Пользователю {user_id}")
        print(f"   ПОЗДРАВЛЯЕМ! Вы полностью прошли дорожную карту: {roadmap_title}")
    
    # Подписка на событие "RoadmapPublished"
    @subscriber.subscribe("RoadmapPublished")
    def on_roadmap_published(payload: dict):
        roadmap_id = payload.get("roadmap_id")
        title = payload.get("title")
        
        print(f"\n📢 [УВЕДОМЛЕНИЕ] Новая дорожная карта опубликована!")
        print(f"   ID: {roadmap_id}")
        print(f"   Название: {title}")
    
    # Тестовый запуск
    print("=" * 50)
    print("Notification Service (Stub)")
    print("=" * 50)
    
    subscriber.start_consuming()
    
    # Тестовые события
    print("\n--- Тестовые события ---")
    subscriber.process_event("StepCompleted", {
        "user_id": "USER-001",
        "step_title": "Git основы",
        "roadmap_id": "RM-001"
    })
    
    subscriber.process_event("RoadmapCompleted", {
        "user_id": "USER-001",
        "roadmap_title": "Как стать джуном"
    })
    
    subscriber.process_event("RoadmapPublished", {
        "roadmap_id": "RM-002",
        "title": "Как стать мидлом"
    })
    
    subscriber.close()