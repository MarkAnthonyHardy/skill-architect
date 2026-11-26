# Skill architect

A skill for Claude (and other AIs) that makes every new skill, and any skill
being edited, follow progressive disclosure: a short `SKILL.md` router, with
reference files loaded only when a "read when" pointer says so, and a small
linter to check the result.

## What it does

- States the three levels: name and description always loaded, `SKILL.md` on
  trigger, reference files on demand and only one level deep.
- Gives a workflow for a new skill (dry run, draft, lint, test triggers) and
  for tidying an existing one (back up, split, verify no rule was lost).
- Ships a template, a review checklist, and a refactoring guide.
- Lints a skill folder for frontmatter, description length and person, line
  counts, links, orphan markdown, and leftover `.bak` files.

## Install

Copy the skill into your Claude skills folder:

```bash
mkdir -p ~/.claude/skills/skill-architect
cp SKILL.md TEMPLATE.md CHECKLIST.md REFACTOR.md lint_skill.py ~/.claude/skills/skill-architect/
chmod +x ~/.claude/skills/skill-architect/lint_skill.py
```

To have it apply automatically, add this line to `~/.claude/CLAUDE.md`:

```
When creating or editing any skill, use the skill-architect skill.
```

In Claude, type `/skill-architect`, or say "use the skill-architect skill", when
you are creating, writing, editing, refactoring, reviewing or tidying a skill.

## Lint

```bash
python3 ~/.claude/skills/skill-architect/lint_skill.py ~/.claude/skills/some-skill
python3 ~/.claude/skills/skill-architect/lint_skill.py --self-test
```

The linter prints PASS, WARN or FAIL. Exit status is 0 for PASS or WARN, and 1
for FAIL.

## Example

You ask Claude to make a skill for filing receipts. Skill architect agrees the
name and trigger words, drafts a short `SKILL.md` from the template, moves the
brand-specific naming rules into `NAMES.md` with a "read when" row in the
routing table, then runs the linter. FAIL findings are fixed before the skill
is installed. Later, when that skill grows past a lean router, the same skill
backs it up, splits it, and checks that every rule from the backup is still
there.

## Licence

MIT.
