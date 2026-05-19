"""Validate every skills/**/SKILL.md against the schema.

Exit non-zero on any violation. Designed for CI.

Usage:
    python scripts/validate.py [--root .]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

try:
    import yaml  # PyYAML
except ImportError:
    print("PyYAML required: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

from schema import (
    ALL_FIELDS,
    ALLOWED_MODELS,
    ALLOWED_STATUSES,
    CATEGORIES,
    MAX_DESCRIPTION_LEN,
    MAX_TAGS,
    NAME_RE,
    REQUIRED_FIELDS,
    TAG_RE,
    Skill,
)

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def parse(path: Path) -> tuple[dict | None, str | None]:
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, "missing YAML frontmatter"
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return None, f"YAML parse error: {e}"
    if not isinstance(data, dict):
        return None, "frontmatter is not a mapping"
    return data, None


def validate_one(path: Path, root: Path) -> tuple[Skill | None, list[str]]:
    errors: list[str] = []
    data, err = parse(path)
    if err:
        return None, [err]

    rel = path.relative_to(root).as_posix()
    folder = path.parent.name
    category_folder = path.parent.parent.name

    for f in REQUIRED_FIELDS:
        if f not in data:
            errors.append(f"missing required field `{f}`")

    extra = set(data) - ALL_FIELDS
    if extra:
        errors.append(f"unknown fields: {sorted(extra)}")

    name = data.get("name")
    if isinstance(name, str):
        if not re.match(NAME_RE, name):
            errors.append(f"name `{name}` not kebab-case")
        if name != folder:
            errors.append(f"name `{name}` != folder `{folder}`")

    desc = data.get("description")
    if isinstance(desc, str):
        if not desc.strip():
            errors.append("description empty")
        if len(desc) > MAX_DESCRIPTION_LEN:
            errors.append(f"description >{MAX_DESCRIPTION_LEN} chars")

    cat = data.get("category")
    if cat not in CATEGORIES:
        errors.append(f"category `{cat}` not in {CATEGORIES}")
    elif cat != category_folder:
        errors.append(f"category `{cat}` != parent folder `{category_folder}`")

    tags = data.get("tags") or []
    if not isinstance(tags, list) or not tags:
        errors.append("tags must be a non-empty list")
    else:
        if len(tags) > MAX_TAGS:
            errors.append(f"too many tags ({len(tags)} > {MAX_TAGS})")
        for t in tags:
            if not isinstance(t, str) or not re.match(TAG_RE, t):
                errors.append(f"bad tag `{t}`")

    model = data.get("model")
    if model is not None and model not in ALLOWED_MODELS:
        errors.append(f"model `{model}` not in {ALLOWED_MODELS}")

    status = data.get("status", "stable")
    if status not in ALLOWED_STATUSES:
        errors.append(f"status `{status}` not in {ALLOWED_STATUSES}")

    if errors:
        return None, errors

    return (
        Skill(
            name=name,
            description=desc,
            category=cat,
            tags=list(tags),
            path=rel,
            model=model,
            version=int(data.get("version", 1)),
            status=status,
            supersedes=list(data.get("supersedes", []) or []),
            related=list(data.get("related", []) or []),
            maintainers=list(data.get("maintainers", []) or []),
        ),
        [],
    )


def iter_skills(root: Path) -> Iterable[Path]:
    return sorted(
        p for p in (root / "skills").rglob("SKILL.md")
        if "_dupes" not in p.parts
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", type=Path)
    args = ap.parse_args()
    root: Path = args.root.resolve()

    skills: list[Skill] = []
    total_errors = 0
    seen_names: dict[str, str] = {}

    for path in iter_skills(root):
        skill, errs = validate_one(path, root)
        if errs:
            total_errors += len(errs)
            rel = path.relative_to(root)
            for e in errs:
                print(f"::error file={rel}::{e}")
            continue
        assert skill is not None
        if skill.name in seen_names:
            total_errors += 1
            print(
                f"::error file={skill.path}::duplicate name `{skill.name}` "
                f"(also at {seen_names[skill.name]})"
            )
        else:
            seen_names[skill.name] = skill.path
        skills.append(skill)

    print(f"validated {len(skills)} skills, {total_errors} error(s)")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())
