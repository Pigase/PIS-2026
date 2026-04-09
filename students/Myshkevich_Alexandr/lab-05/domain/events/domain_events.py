from dataclasses import dataclass
from datetime import datetime


class DomainEvent:
    """Базовый интерфейс для доменных событий"""
    
    def occurred_on(self) -> datetime:
        raise NotImplementedError


@dataclass
class RoadmapCreated(DomainEvent):
    """Событие: дорожная карта создана"""
    roadmap_id: str
    title: str
    description: str
    author_id: str
    difficulty_level: str
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at


@dataclass
class StepAddedToRoadmap(DomainEvent):
    """Событие: шаг добавлен в дорожную карту"""
    roadmap_id: str
    step_id: str
    step_title: str
    step_order: int
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at


@dataclass
class StepRemovedFromRoadmap(DomainEvent):
    """Событие: шаг удалён из дорожной карты"""
    roadmap_id: str
    step_id: str
    step_title: str
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at


@dataclass
class RoadmapPublished(DomainEvent):
    """Событие: дорожная карта опубликована"""
    roadmap_id: str
    title: str
    step_count: int
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at


@dataclass
class RoadmapArchived(DomainEvent):
    """Событие: дорожная карта архивирована"""
    roadmap_id: str
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at


@dataclass
class RoadmapDescriptionUpdated(DomainEvent):
    """Событие: описание дорожной карты обновлено"""
    roadmap_id: str
    old_description: str
    new_description: str
    occurred_at: datetime = None
    
    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.now()
    
    def occurred_on(self) -> datetime:
        return self.occurred_at