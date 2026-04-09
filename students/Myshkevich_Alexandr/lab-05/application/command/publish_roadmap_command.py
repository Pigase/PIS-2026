from dataclasses import dataclass


@dataclass(frozen=True)
class PublishRoadmapCommand:
    """Команда на публикацию дорожной карты"""
    roadmap_id: str

    def __post_init__(self):
        if not self.roadmap_id or not self.roadmap_id.strip():
            raise ValueError("Roadmap ID cannot be empty")