from typing import Optional
from domain.value_objects.pr_link import PRLink


class Step:
    """Entity: Шаг в дорожной карте (не живёт отдельно от Roadmap)"""
    
    def __init__(self, step_id: str, title: str, description: str, order: int):
        self._id = step_id  # ST-2024-001
        self._title = title
        self._description = description
        self._order = order  # порядковый номер (1, 2, 3...)
        self._required_pr = False
        self._pr_link_template: Optional[str] = None
        self._estimated_hours = 0
    
    # ========== БИЗНЕС-МЕТОДЫ ==========
    
    def require_pr(self, pr_template: Optional[str] = None) -> None:
        """Отметить шаг как требующий проверки PR"""
        self._required_pr = True
        self._pr_link_template = pr_template
    
    def remove_pr_requirement(self) -> None:
        """Убрать требование проверки PR"""
        self._required_pr = False
        self._pr_link_template = None
    
    def set_estimated_hours(self, hours: int) -> None:
        """Установить estimated time in hours"""
        if hours < 0:
            raise ValueError("Количество часов не может быть отрицательным")
        self._estimated_hours = hours
    
    # ========== GETTERS ==========
    
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def title(self) -> str:
        return self._title
    
    @property
    def description(self) -> str:
        return self._description
    
    @property
    def order(self) -> int:
        return self._order
    
    @property
    def required_pr(self) -> bool:
        return self._required_pr
    
    @property
    def pr_link_template(self) -> Optional[str]:
        return self._pr_link_template
    
    @property
    def estimated_hours(self) -> int:
        return self._estimated_hours
    
    # ========== РАВЕНСТВО ==========
    
    def __eq__(self, other):
        """Равенство по ID"""
        if not isinstance(other, Step):
            return False
        return self._id == other._id
    
    def __hash__(self):
        return hash(self._id)