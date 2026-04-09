from dataclasses import dataclass


@dataclass(frozen=True)
class GetUserProgressQuery:
    """Запрос на получение прогресса пользователя по дорожной карте"""
    user_id: str
    roadmap_id: str

    def __post_init__(self):
        if not self.user_id or not self.user_id.strip():
            raise ValueError("User ID cannot be empty")
        if not self.roadmap_id or not self.roadmap_id.strip():
            raise ValueError("Roadmap ID cannot be empty")