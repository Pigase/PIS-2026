from dataclasses import dataclass


@dataclass(frozen=True)
class AddStepToRoadmapCommand:
    """Команда на добавление шага в дорожную карту"""
    roadmap_id: str
    step_title: str
    step_description: str
    step_order: int
    requires_pr: bool = False

    def __post_init__(self):
        if not self.roadmap_id or not self.roadmap_id.strip():
            raise ValueError("Roadmap ID cannot be empty")
        if not self.step_title or not self.step_title.strip():
            raise ValueError("Step title cannot be empty")
        if not self.step_description or not self.step_description.strip():
            raise ValueError("Step description cannot be empty")
        if self.step_order < 1:
            raise ValueError("Step order must be positive")