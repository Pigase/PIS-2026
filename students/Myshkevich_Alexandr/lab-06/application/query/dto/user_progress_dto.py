from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class UserProgressDto:
    """DTO для прогресса пользователя (чтение)"""
    user_id: str
    roadmap_id: str
    roadmap_title: str
    total_steps: int
    started_at: datetime
    completed_step_ids: List[str] = field(default_factory=list)
    completed_count: int = 0
    percentage: float = 0.0
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    pr_links: Dict[str, str] = field(default_factory=dict)