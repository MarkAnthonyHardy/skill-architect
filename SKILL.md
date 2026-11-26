---
name: skill-architect
description: Builds and tidies Claude skills so they follow progressive disclosure: a short SKILL.md router plus on-demand reference files, with a lint check. Use when creating, writing, editing, refactoring, reviewing or tidying a skill or SKILL.md, or when the user says skill-architect, /skill-architect or progressive disclosure.
---

# Skill architect

Make every new or edited skill follow progressive disclosure, so only a short
router is loaded at trigger time and the rest is read on demand.

## The three levels
1. **Metadata** (name and description) is always loaded. Keep the description short.
2. **SKILL.md** is loaded when the skill is triggered. Keep it a router: what to
   do, and when to read more.
3. **Reference files** are read only when a "read when" pointer says so, and only
   one level deep.

## Rules
- Description is third person, says what the skill does and when to use it, and
  includes trigger words. Stay under 1024 characters.
- SKILL.md stays under 150 lines (aim for 40–60).
- Each reference file is one level deep and has a "read when" line (in the
  routing table below, or at the top of the file).
- One source of truth: do not repeat a rule in two files.
- Do not explain what Claude already knows. Put deterministic steps in a script.
- Never leave `.bak` files in a skill folder. Move them to
  `~/.claude/skills-archive/<skill-name>/`.

## New skill
1. Dry run: agree the name, trigger words, and which reference files (if any)
   you need. Read [TEMPLATE.md](TEMPLATE.md).
2. Draft from the template. Fill the description and the router; add a reference
   file only when the router would otherwise bloat.
3. Lint: `python3 ~/.claude/skills/skill-architect/lint_skill.py <skill-dir>`.
   Fix every FAIL, then consider each WARN.
4. Test triggers: confirm the description would fire on the phrases the user
   actually says, and would not fire on nearby work this skill is not for.

## Tidying an existing skill
1. Back up the whole skill folder to a timestamped directory outside any skills
   folder (for example `~/.claude/backups-pre-trim/<skill>-<timestamp>/`).
2. Split using [REFACTOR.md](REFACTOR.md). Keep every rule's meaning; move text,
   do not drop it.
3. Lint, then verify no rule from the backup is missing in the new SKILL.md plus
   reference files.

## Read only when needed
| When | Read |
|---|---|
| Drafting a new skill, or you need a skeleton | [TEMPLATE.md](TEMPLATE.md) |
| Reviewing a skill or checking it against the rules | [CHECKLIST.md](CHECKLIST.md) |
| Splitting a large SKILL.md, or tidying an existing skill | [REFACTOR.md](REFACTOR.md) |

Tool: `python3 ~/.claude/skills/skill-architect/lint_skill.py <skill-dir>`.
It prints PASS, WARN or FAIL. `--self-test` runs its tests.
