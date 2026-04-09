"""
E2E-тесты: Полный сценарий Roadmap Flow

Проверка:
- Полный сценарий через HTTP API
- Create Roadmap → Add Step → Publish → Complete Step → Check Progress
"""

import pytest
import json
from unittest.mock import Mock

from infrastructure.adapter.on.roadmap_controller import RoadmapController
from infrastructure.config.dependency_injection import DependencyContainer


@pytest.fixture
def controller():
    """Fixture: RoadmapController с реальным сервисом"""
    container = DependencyContainer()
    return RoadmapController(container.get_roadmap_service())


@pytest.fixture
def cleanup(controller):
    """Очистка после тестов"""
    yield
    # Очищаем созданные карты (опционально)
    from infrastructure.config.database import db
    db.execute_query("DELETE FROM user_progress")
    db.execute_query("DELETE FROM steps")
    db.execute_query("DELETE FROM roadmaps")


class TestRoadmapFlowE2E:
    """E2E-тест полного сценария дорожной карты"""

    def test_complete_roadmap_flow(self, controller, cleanup):
        """
        Сценарий:
        1. Создать дорожную карту
        2. Добавить шаги
        3. Опубликовать карту
        4. Выполнить шаг пользователем
        5. Проверить прогресс
        """
        
        # Step 1: Создать дорожную карту
        create_body = {
            "title": "E2E Тестовая карта",
            "description": "Полный сценарий тестирования",
            "author_id": "E2E-AUTHOR",
            "difficulty_level": "beginner",
            "steps": ["Шаг 1: Git основы", "Шаг 2: Python", "Шаг 3: Первый PR"]
        }
        
        status, response = controller._create_roadmap(create_body)
        assert status == 201
        roadmap_id = response["roadmap_id"]
        assert roadmap_id.startswith("RM-")
        print(f"✅ Карта создана: {roadmap_id}")

        # Step 2: Получить карту (проверка создания)
        status, response = controller._get_roadmap(roadmap_id)
        assert status == 200
        assert response["title"] == "E2E Тестовая карта"
        assert response["status"] == "DRAFT"
        assert response["step_count"] == 3
        print(f"✅ Карта получена, статус: {response['status']}")

        # Step 3: Добавить дополнительный шаг
        add_step_body = {
            "step_title": "Шаг 4: Оформление резюме",
            "step_description": "Подготовить CV для первой работы",
            "step_order": 4,
            "requires_pr": False
        }
        status, response = controller._add_step(roadmap_id, add_step_body)
        assert status == 200
        print(f"✅ Шаг добавлен")

        # Step 4: Проверить количество шагов
        status, response = controller._get_roadmap(roadmap_id)
        assert status == 200
        assert response["step_count"] == 4
        print(f"✅ Всего шагов: {response['step_count']}")

        # Step 5: Опубликовать карту
        status, response = controller._publish_roadmap(roadmap_id)
        assert status == 200
        print(f"✅ Карта опубликована")

        # Step 6: Проверить статус PUBLISHED
        status, response = controller._get_roadmap(roadmap_id)
        assert status == 200
        assert response["status"] == "PUBLISHED"
        print(f"✅ Статус карты: {response['status']}")

        # Step 7: Получить ID шагов из БД
        from infrastructure.config.database import db
        steps_result = db.execute_query(
            "SELECT id FROM steps WHERE roadmap_id = %s ORDER BY \"order\"",
            (roadmap_id,)
        )
        step_ids = [row['id'] for row in steps_result]
        assert len(step_ids) == 4
        print(f"✅ Получены ID шагов: {step_ids}")

        # Step 8: Выполнить первый шаг
        complete_body = {
            "user_id": "E2E-USER-001"
        }
        status, response = controller._complete_step(roadmap_id, step_ids[0], complete_body)
        assert status == 200
        print(f"✅ Шаг 1 выполнен")

        # Step 9: Проверить прогресс
        status, response = controller._get_progress(roadmap_id, "E2E-USER-001")
        assert status == 200
        assert response["completed_count"] == 1
        assert response["total_steps"] == 4
        assert response["percentage"] == 25.0
        assert response["is_completed"] is False
        print(f"✅ Прогресс: {response['percentage']}%")


class TestErrorHandlingE2E:
    """E2E-тесты обработки ошибок"""

    def test_should_return_404_for_nonexistent_roadmap(self, controller):
        """Должен вернуть 404 для несуществующей карты"""
        status, response = controller._get_roadmap("RM-NOT-EXIST-999")
        assert status == 404
        assert "error" in response
        print(f"✅ Ошибка 404 для несуществующей карты")

    def test_should_return_400_for_empty_title(self, controller):
        """Должен вернуть 400 для пустого названия"""
        create_body = {
            "title": "",
            "description": "Описание",
            "author_id": "AUTHOR-001",
            "difficulty_level": "beginner",
            "steps": ["Step 1"]
        }
        status, response = controller._create_roadmap(create_body)
        assert status == 400
        assert "error" in response
        print(f"✅ Ошибка 400 для пустого названия")

    def test_should_return_400_for_empty_steps(self, controller):
        """Должен вернуть 400 для пустого списка шагов"""
        create_body = {
            "title": "Название",
            "description": "Описание",
            "author_id": "AUTHOR-001",
            "difficulty_level": "beginner",
            "steps": []
        }
        status, response = controller._create_roadmap(create_body)
        assert status == 400
        assert "error" in response
        print(f"✅ Ошибка 400 для пустого списка шагов")

    def test_should_return_409_when_publishing_empty_roadmap(self, controller):
        """Должен вернуть 409 при публикации карты без шагов"""
        # Создаём карту без шагов через прямой вызов
        from domain.models.roadmap import Roadmap
        from domain.value_objects.roadmap_difficulty import RoadmapDifficulty, DifficultyLevel
        
        difficulty = RoadmapDifficulty(
            level=DifficultyLevel.BEGINNER,
            estimated_weeks=4,
            min_hours_per_week=5
        )
        roadmap = Roadmap(
            roadmap_id="RM-EMPTY-TEST",
            title="Пустая карта",
            description="Нет шагов",
            difficulty=difficulty,
            author_id="AUTHOR-001"
        )
        from infrastructure.config.dependency_injection import DependencyContainer
        container = DependencyContainer()
        container.roadmap_repository.save(roadmap)
        
        status, response = controller._publish_roadmap("RM-EMPTY-TEST")
        assert status == 409
        assert "error" in response
        print(f"✅ Ошибка 409 при публикации пустой карты")

    def test_should_return_400_for_invalid_difficulty(self, controller):
        """Должен вернуть 400 для некорректного уровня сложности"""
        create_body = {
            "title": "Название",
            "description": "Описание",
            "author_id": "AUTHOR-001",
            "difficulty_level": "expert",
            "steps": ["Step 1"]
        }
        status, response = controller._create_roadmap(create_body)
        assert status == 400
        assert "error" in response
        print(f"✅ Ошибка 400 для некорректного уровня сложности")


class TestListEndpointsE2E:
    """E2E-тесты списковых эндпоинтов"""

    def test_should_list_published_roadmaps(self, controller, cleanup):
        """Должен вернуть список опубликованных карт"""
        # Создаём и публикуем карту
        create_body = {
            "title": "Списочная карта",
            "description": "Для проверки списка",
            "author_id": "E2E-AUTHOR",
            "difficulty_level": "beginner",
            "steps": ["Step 1"]
        }
        status, response = controller._create_roadmap(create_body)
        roadmap_id = response["roadmap_id"]
        controller._publish_roadmap(roadmap_id)
        
        # Получаем список
        status, response = controller._list_published(50, 0, None)
        assert status == 200
        assert isinstance(response, list)
        # Проверяем, что наша карта есть в списке
        found = any(r["roadmap_id"] == roadmap_id for r in response)
        assert found is True
        print(f"✅ Список опубликованных карт содержит {len(response)} карт")

    def test_should_list_roadmaps_by_author(self, controller, cleanup):
        """Должен вернуть список карт автора"""
        author_id = "E2E-AUTHOR-LIST"
        
        # Создаём две карты для автора
        for i in range(2):
            create_body = {
                "title": f"Карта автора {i}",
                "description": "Описание",
                "author_id": author_id,
                "difficulty_level": "beginner",
                "steps": ["Step 1"]
            }
            controller._create_roadmap(create_body)
        
        # Получаем список карт автора
        status, response = controller._list_by_author(author_id, 50, 0)
        assert status == 200
        assert isinstance(response, list)
        assert len(response) >= 2
        # Проверяем, что все карты принадлежат автору
        for r in response:
            assert r["author_id"] == author_id
        print(f"✅ Найдено {len(response)} карт автора {author_id}")

class TestUserProgressFlowE2E:
    """E2E-тесты прогресса пользователя"""

    def test_user_progress_flow(self, controller, cleanup):
        """
        Сценарий прогресса пользователя:
        1. Создать карту
        2. Пользователь выполняет шаги
        3. Проверка прогресса
        """
        user_id = "E2E-PROGRESS-USER"
        
        # Step 1: Создать карту
        create_body = {
            "title": "Карта с PR",
            "description": "Требуется проверка PR",
            "author_id": "E2E-AUTHOR",
            "difficulty_level": "junior",
            "steps": ["Шаг с PR", "Обычный шаг"]
        }
        status, response = controller._create_roadmap(create_body)
        assert status == 201
        roadmap_id = response["roadmap_id"]
        
        # Получаем ID шагов из БД
        from infrastructure.config.database import db
        steps_result = db.execute_query(
            "SELECT id FROM steps WHERE roadmap_id = %s ORDER BY \"order\"",
            (roadmap_id,)
        )
        step_ids = [row['id'] for row in steps_result]
        assert len(step_ids) == 2
        pr_step_id = step_ids[0]
        normal_step_id = step_ids[1]
        print(f"✅ Получены ID шагов: {step_ids}")
        
        # Step 2: Выполнить шаг с PR (с ссылкой)
        complete_body = {
            "user_id": user_id,
            "pr_link": "https://github.com/user/repo/pull/123"
        }
        status, response = controller._complete_step(roadmap_id, pr_step_id, complete_body)
        assert status == 200
        
        # Step 3: Проверить прогресс
        status, response = controller._get_progress(roadmap_id, user_id)
        assert status == 200
        assert response["completed_count"] == 1
        assert response["total_steps"] == 2
        assert response["percentage"] == 50.0
        print(f"✅ Прогресс после 1 шага: {response['percentage']}%")
        
        # Step 4: Выполнить обычный шаг
        complete_body = {"user_id": user_id}
        status, response = controller._complete_step(roadmap_id, normal_step_id, complete_body)
        assert status == 200
        
        # Step 5: Проверить завершение
        status, response = controller._get_progress(roadmap_id, user_id)
        assert status == 200
        assert response["completed_count"] == 2
        assert response["percentage"] == 100.0
        assert response["is_completed"] is True
        print(f"✅ Карта завершена! Прогресс: {response['percentage']}%")