"""Конфигурация CLI-приложения."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional


@dataclass
class Config:
    """Настраиваемые пользователем параметры (вариант №6, этапы 1-2)."""

    package: Optional[str] = None
    repo: Optional[str] = None
    test_mode: bool = False
    version: Optional[str] = None
    ascii_tree: bool = False
    max_depth: Optional[int] = None
    filter_substring: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)

    def as_key_value(self) -> Dict[str, object]:
        """Вернуть параметры в формате ключ-значение."""
        raw = asdict(self)
        return {key: value for key, value in raw.items()}
