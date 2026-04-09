## Инварианты агрегата Roadmap

| Инвариант | Проверка | Исключение |
|-----------|----------|------------|
| Roadmap должна иметь уникальный ID | `if not roadmap_id` в `__init__` | `ValueError` |
| Название Roadmap не может быть пустым | `if not title` в `__init__` | `ValueError` |
| Описание Roadmap не может быть пустым | `if not description` в `__init__` | `ValueError` |
| Roadmap дол. иметь мин1 шаг для публикации | `if len(self._steps) < self.MIN_STEPS` в `publish()` | `DomainException` |
| Roadmap не может иметь больше 20 шагов | `if len(self._steps) >= self.MAX_STEPS` в `add_step()` | `DomainException` |
| Нельзя добавлять шаги в не-DRAFT статусе | `self._ensure_editable()` в `add_step()` | `DomainException` |
| Нельзя публиковать уже опубликованную Roadmap | `if self._status != "DRAFT"` в `publish()` | `DomainException` |
| Нельзя изменять описание в не-DRAFT статусе | `self._ensure_editable()` в `update_description()` | `DomainException` |
| Нельзя архивировать уже архивную Roadmap | `if self._status == "ARCHIVED"` в `archive()` | `DomainException` |
| Дубликаты шагов не допускаются | `if step.id in [s.id for s in self._steps]` в `add_step()` | `DomainException` |