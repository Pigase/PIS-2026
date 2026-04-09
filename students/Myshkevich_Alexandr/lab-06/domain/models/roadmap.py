from typing import List, Optional, Dict
from datetime import datetime
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty
from domain.value_objects.progress_percentage import ProgressPercentage
from domain.exceptions.domain_exception import DomainException
from domain.events.domain_events import StepAddedToRoadmap, RoadmapPublished, RoadmapArchived, RoadmapDescriptionUpdated


class Roadmap:
    """Aggregate Root: Дорожная карта "Как стать джуном" """
    
    MIN_STEPS = 1
    MAX_STEPS = 20
    
    def __init__(self, roadmap_id: str, title: str, description: str, 
                 difficulty: RoadmapDifficulty, author_id: str):
        if not roadmap_id:
            raise ValueError("roadmap_id не может быть пустым")
        if not title:
            raise ValueError("Название Roadmap не может быть пустым")
        if not description:
            raise ValueError("Описание Roadmap не может быть пустым")
        if not author_id:
            raise ValueError("author_id не может быть пустым")
        
        self._id = roadmap_id
        self._title = title
        self._description = description
        self._difficulty = difficulty
        self._author_id = author_id
        
        self._steps: List['Step'] = []
        self._user_progresses: Dict[str, 'UserProgress'] = {}
        
        self._status = "DRAFT"
        self._created_at = datetime.now()
        self._updated_at = datetime.now()
        
        self._events: List = []
    
    def add_step(self, step: 'Step') -> None:
        """Добавить шаг в дорожную карту"""
        self._ensure_editable()
        
        if len(self._steps) >= self.MAX_STEPS:
            raise DomainException(f"Карта уже содержит максимум шагов ({self.MAX_STEPS})")
        
        if step.id in [s.id for s in self._steps]:
            raise DomainException(f"Шаг {step.id} уже существует в карте")
        
        self._steps.append(step)
        self._updated_at = datetime.now()
        
        self._register_event(StepAddedToRoadmap(
            roadmap_id=self._id,
            step_id=step.id,
            step_title=step.title,
            step_order=step.order,
            occurred_at=datetime.now()
        ))
    
    def publish(self) -> None:
        """Опубликовать дорожную карту"""
        if self._status != "DRAFT":
            raise DomainException(f"Нельзя опубликовать карту в статусе {self._status}")
        
        if len(self._steps) < self.MIN_STEPS:
            raise DomainException(f"Карта должна содержать минимум {self.MIN_STEPS} шаг(ов)")
        
        if not self._title or not self._description:
            raise DomainException("Карта должна иметь название и описание")
        
        self._status = "PUBLISHED"
        self._updated_at = datetime.now()
        
        self._register_event(RoadmapPublished(
            roadmap_id=self._id,
            title=self._title,
            step_count=len(self._steps),
            occurred_at=datetime.now()
        ))
    
    def archive(self) -> None:
        """Архивировать дорожную карту"""
        if self._status == "ARCHIVED":
            raise DomainException("Карта уже в архиве")
        
        self._status = "ARCHIVED"
        self._updated_at = datetime.now()
        
        self._register_event(RoadmapArchived(
            roadmap_id=self._id,
            occurred_at=datetime.now()
        ))
    
    def update_description(self, new_description: str) -> None:
        """Обновить описание дорожной карты"""
        self._ensure_editable()
        
        old_description = self._description
        self._description = new_description
        self._updated_at = datetime.now()
        
        self._register_event(RoadmapDescriptionUpdated(
            roadmap_id=self._id,
            old_description=old_description,
            new_description=new_description,
            occurred_at=datetime.now()
        ))
    
    def _ensure_editable(self) -> None:
        """Проверить, можно ли редактировать карту"""
        if self._status != "DRAFT":
            raise DomainException(f"Нельзя изменить карту в статусе {self._status}")
    
    def _register_event(self, event) -> None:
        """Зарегистрировать доменное событие"""
        self._events.append(event)
    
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
    def difficulty(self) -> RoadmapDifficulty:
        return self._difficulty
    
    @property
    def steps(self) -> List['Step']:
        return self._steps.copy()
    
    @property
    def status(self) -> str:
        return self._status
    
    @property
    def step_count(self) -> int:
        return len(self._steps)
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        return self._updated_at
    
    def get_events(self) -> List:
        return self._events.copy()
    
    def clear_events(self) -> None:
        self._events.clear()
    
    def __eq__(self, other):
        if not isinstance(other, Roadmap):
            return False
        return self._id == other._id
    
    def __hash__(self):
        return hash(self._id)