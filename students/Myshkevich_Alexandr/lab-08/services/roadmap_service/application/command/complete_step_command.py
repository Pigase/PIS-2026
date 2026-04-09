from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CompleteStepCommand:
    """Команда на выполнение шага пользователем"""
    user_id: str
    roadmap_id: str
    step_id: str
    pr_link: Optional[str] = None

    def __post_init__(self):
        if not self.user_id or not self.user_id.strip():
            raise ValueError("User ID cannot be empty")
        if not self.roadmap_id or not self.roadmap_id.strip():
            raise ValueError("Roadmap ID cannot be empty")
        if not self.step_id or not self.step_id.strip():
            raise ValueError("Step ID cannot be empty")
        if self.pr_link and not self.pr_link.strip():
            raise ValueError("PR link cannot be empty if provided")