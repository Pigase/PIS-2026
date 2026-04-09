"""Value Object: Ссылка на Pull Request"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class PRLink:
    """Value Object: Ссылка на GitHub Pull Request"""
    
    url: str  # "https://github.com/user/repo/pull/123"
    
    def __post_init__(self):
        """Валидация при создании"""
        if not self.url:
            raise ValueError("PR link cannot be empty")
        
        # Простая валидация GitHub PR URL
        github_pattern = r'^https?://github\.com/[\w.-]+/[\w.-]+/pull/\d+$'
        
        if not re.match(github_pattern, self.url):
            raise ValueError(f"Invalid GitHub PR URL: {self.url}")
    
    def get_repo_name(self) -> str:
        """Извлечь имя репозитория из URL"""
        parts = self.url.split('/')
        if len(parts) >= 5:
            return f"{parts[3]}/{parts[4]}"
        return ""
    
    def get_pr_number(self) -> str:
        """Извлечь номер PR из URL"""
        parts = self.url.split('/')
        if len(parts) >= 7:
            return parts[6]
        return ""
    
    def is_valid_github_url(self) -> bool:
        """Проверить, является ли ссылка валидной GitHub URL"""
        return bool(re.match(r'^https?://github\.com/[\w.-]+/[\w.-]+/pull/\d+$', self.url))