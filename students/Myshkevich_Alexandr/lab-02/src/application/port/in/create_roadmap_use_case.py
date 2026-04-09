from abc import ABC, abstractmethod

class CreateRoadmapCommand:
    """DTO для команды создания дорожной карты"""
    def __init__(self, title: str, description: str, steps: list):
        self.title = title
        self.description = description
        self.steps = steps

class CreateRoadmapUseCase(ABC):
    """Входящий порт: создание дорожной карты"""
    
    @abstractmethod
    def create_roadmap(self, command: CreateRoadmapCommand) -> str:
        """
        Создаёт дорожную карту и возвращает её ID
        :param command: Данные для создания
        :return: ID созданной дорожной карты
        """
        pass