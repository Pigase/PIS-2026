from dataclasses import dataclass


@dataclass(frozen=True)
class ListRoadmapsByAuthorQuery:
    """Запрос на получение всех дорожных карт автора"""
    author_id: str
    limit: int = 50
    offset: int = 0

    def __post_init__(self):
        if not self.author_id or not self.author_id.strip():
            raise ValueError("Author ID cannot be empty")
        if self.limit < 1 or self.limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        if self.offset < 0:
            raise ValueError("Offset cannot be negative")