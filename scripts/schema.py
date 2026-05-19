"""Schema + constants for SKILL.md frontmatter."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

CATEGORIES: tuple[str, ...] = (
    "languages",
    "frameworks",
    "architecture",
    "backend",
    "frontend",
    "mobile",
    "data",
    "ml-ai",
    "devops",
    "cloud",
    "observability",
    "security",
    "testing",
    "debugging",
    "reviewing",
    "refactoring",
    "workflows",
    "product",
    "business",
    "blockchain",
    "reverse-eng",
    "meta",
)

ALLOWED_MODELS: tuple[str, ...] = ("opus", "sonnet", "haiku")
ALLOWED_STATUSES: tuple[str, ...] = ("experimental", "beta", "stable", "deprecated")

REQUIRED_FIELDS: tuple[str, ...] = ("name", "description", "category", "tags")
OPTIONAL_FIELDS: tuple[str, ...] = (
    "model",
    "version",
    "status",
    "supersedes",
    "related",
    "maintainers",
)
ALL_FIELDS: frozenset[str] = frozenset(REQUIRED_FIELDS + OPTIONAL_FIELDS)

NAME_RE = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
TAG_RE = NAME_RE
MAX_DESCRIPTION_LEN = 500
MAX_TAGS = 6


@dataclass
class Skill:
    name: str
    description: str
    category: str
    tags: List[str]
    path: str  # relative path to SKILL.md
    model: Optional[str] = None
    version: int = 1
    status: str = "stable"
    supersedes: List[str] = field(default_factory=list)
    related: List[str] = field(default_factory=list)
    maintainers: List[str] = field(default_factory=list)
