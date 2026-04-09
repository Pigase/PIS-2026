class RoadmapService:
    """Реализация use-cases для управления дорожными картами"""
    
    def __init__(self, repository, notification_service):
        self.repository = repository
        self.notification_service = notification_service
    
    def create_roadmap(self, command):
        # TODO: реализовать в Lab #4
        # 1. Создать Roadmap (domain)
        # 2. Сохранить через repository
        # 3. Вернуть ID
        raise NotImplementedError("Будет реализовано в Lab #4")
    
    def get_progress(self, user_id: str, roadmap_id: str):
        # TODO: реализовать в Lab #4
        raise NotImplementedError("Будет реализовано в Lab #4")