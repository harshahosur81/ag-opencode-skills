---
# REQUIRED -------------------------------------------------------------------
name: my-skill-name              # kebab-case, must match folder name, globally unique
description: One-sentence trigger. When should the agent reach for this skill?
category: backend                # one of: see scripts/schema.py CATEGORIES
tags: [python, api, async]       # 1..6 freeform tags, lowercase-kebab

# OPTIONAL -------------------------------------------------------------------
model: opus                      # opus | sonnet | haiku   (omit = inherit)
version: 1                       # bump on breaking change
status: stable                   # experimental | beta | stable | deprecated
supersedes: []                   # list of skill names this replaces
related: [other-skill]           # cross-links rendered in index
maintainers: ["@harshahosur81"]
---

# <Skill Title>

One-paragraph purpose. What problem does this skill solve and when does the agent
invoke it? Keep above 200 chars so the index can excerpt the first line.

## When to use

- Concrete trigger 1
- Concrete trigger 2

## When NOT to use

- Anti-pattern 1
- Anti-pattern 2

## Workflow

1. Step one.
2. Step two.

## Examples

```text
user: ...
agent: ...
```

## References

- Links, RFCs, docs.
