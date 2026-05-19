"""One-shot migration: flat skills/<name>/ → skills/<category>/<new-name>/.

Reads mapping.csv. For each row:
  - "drop" in notes → quarantine under skills/_dupes/<original>/ with
    status=deprecated. Content preserved for manual reconciliation.
  - otherwise → move folder to skills/<category>/<proposed_name>/, rewrite
    frontmatter with category + inferred tags. Preserves description, model,
    and the body unchanged. Subfolders (scripts/, examples/, resources/)
    move along with the skill.

Idempotent enough to re-run after deleting derived dirs; otherwise this
script is intended to be executed exactly once.

Usage:
    python scripts/migrate.py [--root .] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML required: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

STOP = {
    "pro", "expert", "specialist", "engineer", "patterns", "templates",
    "configuration", "optimization", "architect", "handler", "framework",
    "dev", "development", "implementation", "design", "advanced", "modern",
    "the", "and", "for", "with",
}

FM_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.DOTALL)


def infer_tags(current: str, category: str) -> list[str]:
    seen: list[str] = [category]
    for w in current.split("-"):
        if w in STOP or w == category or w in seen:
            continue
        if len(seen) >= 6:
            break
        seen.append(w)
    if len(seen) == 1:
        seen.append(current)  # ensure >=2 tags
    return seen[:6]


def split_fm(text: str) -> tuple[dict, str]:
    m = FM_RE.match(text)
    if not m:
        return {}, text
    fm = yaml.safe_load(m.group(1)) or {}
    return (fm if isinstance(fm, dict) else {}), m.group(2)


def dump(fm: dict, body: str) -> str:
    head = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip()
    if not body.startswith("\n"):
        body = "\n" + body
    return f"---\n{head}\n---{body}"


def move_folder(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    root: Path = args.root.resolve()
    skills_dir = root / "skills"
    dupes_dir = skills_dir / "_dupes"
    mapping = root / "mapping.csv"

    rows = list(csv.DictReader(mapping.open(encoding="utf-8")))
    moved = quarantined = missing = collisions = 0

    for r in rows:
        cur = r["current_name"].strip()
        cat = r["proposed_category"].strip()
        new = r["proposed_name"].strip()
        notes = r["notes"].strip().lower()
        src = skills_dir / cur

        if not src.exists():
            print(f"MISS  {cur} (source folder not found)")
            missing += 1
            continue

        if "drop" in notes:
            dst = dupes_dir / cur
            if dst.exists():
                print(f"SKIP  dup already quarantined: {cur}")
                continue
            print(f"DUP   {cur} → skills/_dupes/{cur}")
            if not args.dry_run:
                move_folder(src, dst)
                sm = dst / "SKILL.md"
                if sm.exists():
                    fm, body = split_fm(sm.read_text(encoding="utf-8"))
                    fm["status"] = "deprecated"
                    fm.setdefault("supersedes", [])
                    if new and new not in fm["supersedes"]:
                        fm["supersedes"].append(new)
                    sm.write_text(dump(fm, body), encoding="utf-8")
            quarantined += 1
            continue

        dst = skills_dir / cat / new
        if dst.exists():
            print(f"COLL  {cur} → {cat}/{new} (destination exists)")
            collisions += 1
            continue

        sm_src = src / "SKILL.md"
        fm: dict = {}
        body = ""
        if sm_src.exists():
            fm, body = split_fm(sm_src.read_text(encoding="utf-8"))

        new_fm = {
            "name": new,
            "description": (fm.get("description") or "").strip() or f"{new} skill.",
            "category": cat,
            "tags": infer_tags(cur, cat),
        }
        model = fm.get("model")
        if model in ("opus", "sonnet", "haiku"):
            new_fm["model"] = model
        status = fm.get("status")
        if status in ("experimental", "beta", "stable", "deprecated"):
            new_fm["status"] = status

        print(f"MOVE  {cur} → {cat}/{new}  tags={new_fm['tags']}")
        if not args.dry_run:
            move_folder(src, dst)
            (dst / "SKILL.md").write_text(dump(new_fm, body), encoding="utf-8")
        moved += 1

    print(
        f"\nDone: moved={moved} quarantined={quarantined} "
        f"missing={missing} collisions={collisions}"
    )
    return 1 if collisions or missing else 0


if __name__ == "__main__":
    sys.exit(main())
