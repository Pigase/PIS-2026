class Roadmap:
    """Доменная модель: Дорожная карта"""
    
    def __init__(self, roadmap_id: str, title: str, description: str):
        self.id = roadmap_id
        self.title = title
        self.description = description
        self.steps = []
    
    def add_step(self, step_title: str):
        """Добавить шаг в дорожную карту"""
        self.steps.append(step_title)
        # Полную бизнес-логику добавим в Lab #3