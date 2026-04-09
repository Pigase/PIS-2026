"""
RoadmapProjection: Обработчик событий для синхронизации Read Model

Слушает доменные события и обновляет RoadmapView и UserProgressView
Предметная область: Roadmaps «Как стать джуном»
"""

import json
from datetime import datetime
from typing import Optional

from domain.events.domain_events import (
    RoadmapCreated,
    StepAddedToRoadmap,
    StepRemovedFromRoadmap,
    RoadmapPublished,
    RoadmapArchived,
    RoadmapDescriptionUpdated
)

from infrastructure.config.database import db


class RoadmapProjection:
    """
    Projection Handler: События → RoadmapView
    
    Паттерн: Event Sourcing Projection
    Ответственность: Синхронизация Write Model и Read Model
    """

    def __init__(self):
        pass

    def on_roadmap_created(self, event: RoadmapCreated):
        """
        Обработка события: RoadmapCreated
        
        Действие: INSERT в roadmap_views
        """
        # Преобразуем сложность
        difficulty_map = {
            "beginner": "beginner",
            "junior": "junior",
            "middle": "middle",
            "senior": "senior"
        }
        difficulty_level = difficulty_map.get(event.difficulty_level, "beginner")
        
        # Вставляем проекцию
        db.execute_query("""
            INSERT INTO roadmap_views (
                roadmap_id, title, description, status, author_id,
                difficulty_level, estimated_weeks, min_hours_per_week, total_hours,
                steps_count, steps_with_pr_count, steps_titles,
                created_at, updated_at, published_at, archived_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            event.roadmap_id, event.title, event.description, "DRAFT", event.author_id,
            difficulty_level, 4, 5, 20,
            0, 0, json.dumps([]),
            event.occurred_at, None, None, None
        ))

    def on_step_added_to_roadmap(self, event: StepAddedToRoadmap):
        """
        Обработка события: StepAddedToRoadmap
        
        Действие: UPDATE roadmap_views (увеличить steps_count, добавить шаг)
        """
        # Получаем текущие данные
        result = db.execute_query(
            "SELECT steps_count, steps_with_pr_count, steps_titles FROM roadmap_views WHERE roadmap_id = %s",
            (event.roadmap_id,)
        )
        
        if result:
            row = result[0]
            steps_count = row['steps_count'] + 1
            steps_titles = row['steps_titles']
            
            # Если steps_titles уже список, используем его, иначе парсим JSON
            if isinstance(steps_titles, str):
                steps_titles = json.loads(steps_titles)
            elif steps_titles is None:
                steps_titles = []
            # Если уже список, оставляем как есть
            
            steps_titles.append(event.step_title)
            
            db.execute_query("""
                UPDATE roadmap_views 
                SET steps_count = %s, steps_titles = %s, updated_at = %s
                WHERE roadmap_id = %s
            """, (
                steps_count, json.dumps(steps_titles), datetime.now(), event.roadmap_id
            ))

    def on_roadmap_published(self, event: RoadmapPublished):
        """
        Обработка события: RoadmapPublished
        
        Действие: UPDATE roadmap_views SET status='PUBLISHED', published_at=...
        """
        db.execute_query("""
            UPDATE roadmap_views 
            SET status = 'PUBLISHED', published_at = %s, updated_at = %s
            WHERE roadmap_id = %s
        """, (
            event.occurred_at, datetime.now(), event.roadmap_id
        ))

    def on_roadmap_archived(self, event: RoadmapArchived):
        """
        Обработка события: RoadmapArchived
        
        Действие: UPDATE roadmap_views SET status='ARCHIVED', archived_at=...
        """
        db.execute_query("""
            UPDATE roadmap_views 
            SET status = 'ARCHIVED', archived_at = %s, updated_at = %s
            WHERE roadmap_id = %s
        """, (
            event.occurred_at, datetime.now(), event.roadmap_id
        ))

    def on_roadmap_description_updated(self, event: RoadmapDescriptionUpdated):
        """
        Обработка события: RoadmapDescriptionUpdated
        
        Действие: UPDATE roadmap_views SET description=...
        """
        db.execute_query("""
            UPDATE roadmap_views 
            SET description = %s, updated_at = %s
            WHERE roadmap_id = %s
        """, (
            event.new_description, datetime.now(), event.roadmap_id
        ))


class UserProgressProjection:
    """
    Projection Handler: События → UserProgressView
    
    Обрабатывает события связанные с прогрессом пользователя
    """

    def __init__(self):
        pass

    def update_user_progress_view(self, user_id: str, roadmap_id: str):
        """
        Обновить проекцию прогресса пользователя
        
        Действие: UPSERT в user_progress_views
        """
        # Получаем данные из write моделей
        roadmap_result = db.execute_query(
            "SELECT title, status, steps_count FROM roadmap_views WHERE roadmap_id = %s",
            (roadmap_id,)
        )
        
        progress_result = db.execute_query(
            "SELECT completed_step_ids, started_at, completed_at, pr_links FROM user_progress WHERE user_id = %s AND roadmap_id = %s",
            (user_id, roadmap_id)
        )
        
        if roadmap_result and progress_result:
            roadmap = roadmap_result[0]
            progress = progress_result[0]
            
            completed_step_ids = progress['completed_step_ids'] if progress['completed_step_ids'] else []
            if isinstance(completed_step_ids, str):
                completed_step_ids = json.loads(completed_step_ids)
            completed_count = len(completed_step_ids)
            total_steps = roadmap['steps_count']
            percentage = (completed_count / total_steps * 100) if total_steps > 0 else 0
            is_completed = completed_count == total_steps and total_steps > 0
            
            # Проверяем существует ли уже запись
            existing = db.execute_query(
                "SELECT user_id FROM user_progress_views WHERE user_id = %s AND roadmap_id = %s",
                (user_id, roadmap_id)
            )
            
            pr_links = progress['pr_links'] if progress['pr_links'] else {}
            if isinstance(pr_links, str):
                pr_links = json.loads(pr_links)
            
            if existing:
                db.execute_query("""
                    UPDATE user_progress_views 
                    SET roadmap_title = %s, roadmap_status = %s, total_steps = %s,
                        completed_step_ids = %s, completed_count = %s, percentage = %s,
                        pr_links = %s, completed_at = %s, last_activity_at = %s, is_completed = %s
                    WHERE user_id = %s AND roadmap_id = %s
                """, (
                    roadmap['title'], roadmap['status'], total_steps,
                    json.dumps(completed_step_ids), completed_count, percentage,
                    json.dumps(pr_links), progress['completed_at'], datetime.now(), is_completed,
                    user_id, roadmap_id
                ))
            else:
                db.execute_query("""
                    INSERT INTO user_progress_views (
                        user_id, roadmap_id, roadmap_title, roadmap_status, total_steps,
                        completed_step_ids, completed_count, percentage, pr_links,
                        started_at, completed_at, last_activity_at, is_completed
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    user_id, roadmap_id, roadmap['title'], roadmap['status'], total_steps,
                    json.dumps(completed_step_ids), completed_count, percentage,
                    json.dumps(pr_links), progress['started_at'], progress['completed_at'],
                    datetime.now(), is_completed
                ))


class EventBus:
    """
    Event Bus: Публикация событий и вызов projection handlers
    
    Паттерн: Observer / Mediator
    """

    def __init__(self):
        self.roadmap_projection = RoadmapProjection()
        self.user_progress_projection = UserProgressProjection()
        self.handlers = {
            "RoadmapCreated": self.roadmap_projection.on_roadmap_created,
            "StepAddedToRoadmap": self.roadmap_projection.on_step_added_to_roadmap,
            "RoadmapPublished": self.roadmap_projection.on_roadmap_published,
            "RoadmapArchived": self.roadmap_projection.on_roadmap_archived,
            "RoadmapDescriptionUpdated": self.roadmap_projection.on_roadmap_description_updated
        }

    def publish(self, event):
        """Публикация события"""
        event_type = event.__class__.__name__
        handler = self.handlers.get(event_type)

        if handler:
            handler(event)
        else:
            print(f"⚠️ No handler for event: {event_type}")

    def publish_roadmap_events(self, roadmap):
        """Публикация всех событий из агрегата"""
        events = roadmap.get_events()
        for event in events:
            self.publish(event)
        roadmap.clear_events()