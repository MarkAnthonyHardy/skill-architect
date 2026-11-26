# Skill template

Read when: drafting a new skill, or you need a skeleton.

Copy the skeletons below. Rename the skill and the reference file. Delete any
reference file you do not need. Do not add a file until the router would
otherwise go over the line budget.

## SKILL.md skeleton

```markdown
---
name: example-skill
description: Does one job, in the third person, in one short sentence. Use when the user says the trigger words, or asks to do that job.
---

# Example skill

One short paragraph: what this skill does and the outcome of a successful run.

## Workflow
1. First step.
2. Next step. If the detail lives in a reference file, point at it rather than
   inlining it.
3. Lint if you changed the skill files:
   `python3 ~/.claude/skills/skill-architect/lint_skill.py <skill-dir>`.

## Read only when needed
| When | Read |
|---|---|
| The branch or detail that does not belong in the router | [REFERENCE.md](REFERENCE.md) |
```

## Reference-file skeleton

Keep each file one level deep: SKILL.md links here, and this file does not
require a further file to be read. A "read when" line at the top is enough if
the routing table already names the file; keep both in sync.

```markdown
# Reference topic

Read when: the routing-table condition that should cause this file to be opened.

The rules, steps or facts that would have bloated SKILL.md. State each rule once.
Do not repeat text that already lives in SKILL.md.
```
