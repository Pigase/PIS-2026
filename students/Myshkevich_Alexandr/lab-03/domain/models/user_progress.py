"""Entity: Прогресс пользователя"""

from typing import List, Dict, Optional


class UserProgress:
    """Entity: Прогресс пользователя по дорожной карте"""
    
    def __init__(self, user_id: str, roadmap_id: str):
        self._user_id = user_id  # USR-001
        self._roadmap_id = roadmap_id  # RM-2024-001
        self._completed_step_ids: List[str] = []  # ID завершённых шагов
        self._current_step_index = 0  # текущий шаг (порядковый номер)
        self._started_at = None
        self._completed_at = None
        self._pr_links: Dict[str, str] = {}  # step_id -> pr_link
    
    def complete_step(self, step_id: str, pr_link: Optional[str] = None) -> None:
        """Отметить шаг как выполненный"""
        if step_id in self._completed_step_ids:
            raise ValueError(f"Шаг {step_id} уже выполнен")
        
        # Проверка последовательности (нельзя пропустить шаг)
        # Эта логика будет проверять, что предыдущие шаги выполнены
        # Подробная реализация в Lab #3
        
        self._completed_step_ids.append(step_id)
        
        if pr_link:
            self._pr_links[step_id] = pr_link
    
    def add_pr_link(self, step_id: str, pr_link: str) -> None:
        """Добавить ссылку на PR для шага"""
        if step_id not in self._completed_step_ids:
            raise ValueError(f"Шаг {step_id} ещё не выполнен")
        
        self._pr_links[step_id] = pr_link
    
    def get_progress_percentage(self, total_steps: int) -> float:
        """Рассчитать процент выполнения"""
        if total_steps == 0:
            return 0.0
        
        return (len(self._completed_step_ids) / total_steps) * 100
    
    def is_completed(self, total_steps: int) -> bool:
        """Проверить, завершена ли вся дорожная карта"""
        return len(self._completed_step_ids) == total_steps
    
    def complete_roadmap(self) -> None:
        """Отметить всю дорожную карту как завершённую"""
        # Будет вызвано, когда все шаги выполнены
        from datetime import datetime
        self._completed_at = datetime.now()
    
    @property
    def user_id(self) -> str:
        return self._user_id
    
    @property
    def roadmap_id(self) -> str:
        return self._roadmap_id
    
    @property
    def completed_step_ids(self) -> List[str]:
        return self._completed_step_ids.copy()
    
    @property
    def completed_count(self) -> int:
        return len(self._completed_step_ids)
    
    @property
    def current_step_index(self) -> int:
        return self._current_step_index
    
    @property
    def started_at(self):
        return self._started_at
    
    @property
    def completed_at(self):
        return self._completed_at
    
    @property
    def pr_links(self) -> Dict[str, str]:
        return self._pr_links.copy()
    
    def __eq__(self, other):
        """Равенство по user_id и roadmap_id"""
        if not isinstance(other, UserProgress):
            return False
        return self._user_id == other._user_id and self._roadmap_id == other._roadmap_id
    
    def __hash__(self):
        return hash((self._user_id, self._roadmap_id))