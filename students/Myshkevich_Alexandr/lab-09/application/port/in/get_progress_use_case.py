from abc import ABC, abstractmethod

class GetProgressUseCase(ABC):
    """Входящий порт: получение прогресса по дорожной карте"""
    
    @abstractmethod
    def get_progress(self, user_id: str, roadmap_id: str) -> dict:
        """
        Получает прогресс пользователя по дорожной карте
        :param user_id: Идентификатор пользователя
        :param roadmap_id: Идентификатор дорожной карты
        :return: Словарь с прогрессом (completed_steps, total_steps, percentage)
        """
        pass