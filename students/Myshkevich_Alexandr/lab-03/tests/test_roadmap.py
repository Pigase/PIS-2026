import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath('.')))

import pytest
from datetime import datetime
from domain.models.roadmap import Roadmap
from domain.models.step import Step
from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
from domain.exceptions.domain_exception import DomainException


class TestRoadmap:
    
    def setup_method(self):
        self.difficulty = RoadmapDifficulty(
            level=DifficultyLevel.BEGINNER,
            estimated_weeks=4,
            min_hours_per_week=5
        )
        self.roadmap = Roadmap(
            roadmap_id="RM-001",
            title="Как стать джуном",
            description="Путь от новичка до первого PR",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        self.step1 = Step(
            step_id="ST-001",
            title="Git основы",
            description="Изучить базовые команды Git",
            order=1
        )
        self.step2 = Step(
            step_id="ST-002",
            title="Python",
            description="Изучить основы Python",
            order=2
        )
    
    def test_should_not_publish_empty_roadmap(self):
        """Тест: Нельзя опубликовать пустую дорожную карту (без шагов)"""
        with pytest.raises(DomainException, match="должна содержать минимум 1 шаг"):
            self.roadmap.publish()
    
    def test_should_not_add_step_to_published_roadmap(self):
        """Тест: Нельзя добавлять шаги в опубликованную карту"""
        self.roadmap.add_step(self.step1)
        self.roadmap.publish()
        
        with pytest.raises(DomainException, match="Нельзя изменить карту в статусе"):
            self.roadmap.add_step(self.step2)
    
    def test_should_not_exceed_max_steps(self):
        """Тест: Нельзя добавить больше 20 шагов"""
        for i in range(20):
            step = Step(
                step_id=f"ST-{i:03d}",
                title=f"Шаг {i}",
                description=f"Описание шага {i}",
                order=i
            )
            self.roadmap.add_step(step)
        
        extra_step = Step(
            step_id="ST-999",
            title="Лишний шаг",
            description="Этот шаг не должен добавиться",
            order=21
        )
        
        with pytest.raises(DomainException, match="максимум шагов"):
            self.roadmap.add_step(extra_step)
    
    def test_should_not_add_duplicate_step(self):
        """Тест: Нельзя добавить дубликат шага"""
        self.roadmap.add_step(self.step1)
        
        duplicate_step = Step(
            step_id="ST-001",
            title="Git основы дубль",
            description="Дубликат",
            order=1
        )
        
        with pytest.raises(DomainException, match="уже существует"):
            self.roadmap.add_step(duplicate_step)
    
    def test_should_publish_roadmap_with_min_steps(self):
        """Тест: Карту можно опубликовать если есть минимум 1 шаг"""
        self.roadmap.add_step(self.step1)
        self.roadmap.publish()
        
        assert self.roadmap.status == "PUBLISHED"
    
    def test_should_not_publish_already_published_roadmap(self):
        """Тест: Нельзя опубликовать уже опубликованную карту"""
        self.roadmap.add_step(self.step1)
        self.roadmap.publish()
        
        with pytest.raises(DomainException, match="Нельзя опубликовать карту в статусе"):
            self.roadmap.publish()
    
    def test_should_not_update_description_of_published_roadmap(self):
        """Тест: Нельзя изменять описание у опубликованной карты"""
        self.roadmap.add_step(self.step1)
        self.roadmap.publish()
        
        with pytest.raises(DomainException, match="Нельзя изменить карту в статусе"):
            self.roadmap.update_description("Новое описание")
    
    def test_should_update_description_of_draft_roadmap(self):
        """Тест: Можно изменять описание у черновика"""
        self.roadmap.add_step(self.step1)
        old_description = self.roadmap.description
        new_description = "Обновлённое описание"
        
        self.roadmap.update_description(new_description)
        
        assert self.roadmap.description == new_description
        assert self.roadmap.description != old_description
    
    def test_should_archive_roadmap(self):
        """Тест: Можно архивировать дорожную карту"""
        self.roadmap.add_step(self.step1)
        self.roadmap.archive()
        
        assert self.roadmap.status == "ARCHIVED"
    
    def test_should_not_archive_already_archived_roadmap(self):
        """Тест: Нельзя архивировать уже архивную карту"""
        self.roadmap.add_step(self.step1)
        self.roadmap.archive()
        
        with pytest.raises(DomainException, match="уже в архиве"):
            self.roadmap.archive()
    
    def test_should_register_event_when_published(self):
        """Тест: При публикации должно регистрироваться событие"""
        self.roadmap.add_step(self.step1)
        self.roadmap.publish()
        
        events = self.roadmap.get_events()
        assert len(events) == 2
        assert events[1].__class__.__name__ == "RoadmapPublished"
        assert events[1].roadmap_id == "RM-001"
    
    def test_should_register_event_when_step_added(self):
        """Тест: При добавлении шага должно регистрироваться событие"""
        self.roadmap.add_step(self.step1)
        
        events = self.roadmap.get_events()
        assert len(events) == 1
        assert events[0].__class__.__name__ == "StepAddedToRoadmap"
        assert events[0].step_id == "ST-001"
    
    def test_should_register_event_when_description_updated(self):
        """Тест: При обновлении описания должно регистрироваться событие"""
        self.roadmap.add_step(self.step1)
        self.roadmap.update_description("Новое описание")
        
        events = self.roadmap.get_events()
        assert len(events) == 2
        assert events[1].__class__.__name__ == "RoadmapDescriptionUpdated"
    
    def test_should_clear_events(self):
        """Тест: События можно очистить после сохранения"""
        self.roadmap.add_step(self.step1)
        self.roadmap.clear_events()
        
        events = self.roadmap.get_events()
        assert len(events) == 0
    
    def test_should_not_create_roadmap_without_title(self):
        """Тест: Нельзя создать карту без названия"""
        with pytest.raises(ValueError, match="Название Roadmap не может быть пустым"):
            Roadmap(
                roadmap_id="RM-002",
                title="",
                description="Описание",
                difficulty=self.difficulty,
                author_id="AUTHOR-001"
            )
    
    def test_should_not_create_roadmap_without_description(self):
        """Тест: Нельзя создать карту без описания"""
        with pytest.raises(ValueError, match="Описание Roadmap не может быть пустым"):
            Roadmap(
                roadmap_id="RM-002",
                title="Название",
                description="",
                difficulty=self.difficulty,
                author_id="AUTHOR-001"
            )
    
    def test_equality_by_id(self):
        """Тест: Равенство определяется только по ID"""
        roadmap1 = Roadmap(
            roadmap_id="RM-001",
            title="Карта 1",
            description="Описание 1",
            difficulty=self.difficulty,
            author_id="AUTHOR-001"
        )
        roadmap2 = Roadmap(
            roadmap_id="RM-001",
            title="Карта 2",
            description="Описание 2",
            difficulty=self.difficulty,
            author_id="AUTHOR-002"
        )
        
        assert roadmap1 == roadmap2
        assert hash(roadmap1) == hash(roadmap2)