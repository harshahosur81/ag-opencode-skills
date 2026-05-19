# Contributing a skill

## Quick start

1. Copy `SKILL_TEMPLATE.md` to `skills/<category>/<your-skill-name>/SKILL.md`.
2. Fill in the frontmatter. `name` MUST equal the folder name and be globally unique.
3. Pick a `category` from the list in `scripts/schema.py` (`CATEGORIES`). If nothing
   fits, open a PR adding the category first.
4. Run validation locally:

   ```bash
   pip install pyyaml
   python scripts/validate.py
   python scripts/build_index.py   # regenerates README + category indexes
   ```

5. Commit the regenerated index files alongside the skill.

## Frontmatter reference

| field | required | notes |
| --- | --- | --- |
| `name` | yes | kebab-case, == folder name, unique repo-wide |
| `description` | yes | <=280 chars, one-line trigger |
| `category` | yes | one of `CATEGORIES` |
| `tags` | yes | 1–6 lowercase-kebab tags |
| `model` | no | `opus` \| `sonnet` \| `haiku` |
| `version` | no | bump on breaking change |
| `status` | no | `experimental` \| `beta` \| `stable` \| `deprecated` |
| `supersedes` | no | list of skill names this replaces |
| `related` | no | cross-link skill names |
| `maintainers` | no | GitHub handles |

## Renaming or deleting a skill

- Add a stub SKILL.md with `status: deprecated` and `supersedes: []` pointing to
  the new name. Remove after one release.
- Update `related:` in any other skill that linked to it.

## Style

- One purpose per skill. If you're tempted to write "and also", split it.
- Prefer concrete triggers ("when migrating Django 4 → 5") over vague ones
  ("for Django stuff").
- Put helper scripts under `scripts/`, examples under `examples/`, assets under
  `resources/`. Anything else gets flagged in review.

## CI

Every PR runs:

- `python scripts/validate.py` — schema, duplicate-name, folder/category match.
- `python scripts/build_index.py --check` — index drift detector.

Failing either blocks merge.
