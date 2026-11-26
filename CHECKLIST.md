# Skill review checklist

Read when: reviewing a skill or checking it against the rules.

Run the linter first, then use this list for what a script cannot see.

```bash
python3 ~/.claude/skills/skill-architect/lint_skill.py <skill-dir>
```

The linter already checks frontmatter, description length and person, line
counts, that links are one level deep and exist, orphan markdown files, and
`.bak` files. It prints PASS, WARN or FAIL.

## Description (always loaded)
- Third person: "Processes spreadsheets…" not "I can help you…"
- Says what the skill does and when to use it, with the words the user actually
  says (and `/skill-name` if they type that).
- Under 1024 characters, and no longer than it needs to be.
- Does not fire on nearby work this skill is not for. If another skill is the
  right one, say so.

## SKILL.md (loaded on trigger)
- A router, not an essay. Aim for 40–60 lines; never over 150.
- Steps a session must follow live here. Branch-only detail lives in a
  reference file listed in the routing table.
- No rule is repeated in two places.
- Nothing is explained that Claude already knows.

## Reference files (loaded on demand)
- One level deep, each with a "read when" line (table row or line at the top).
- Linked from SKILL.md. No file is reachable only through another reference file.
- Scripts cover deterministic steps; markdown covers judgement.

## Folder hygiene
- No `.bak` files in the skill folder. Archive them at
  `~/.claude/skills-archive/<skill-name>/`.
- Do not invent a second skill that does the same job. Extend the existing one,
  or make this one the skill to use and point the other at it.

## After a tidy
- Every rule from the backup is still present in SKILL.md plus the reference
  files, even if the wording is shorter.
- Trigger phrases still match how the user asks for the work.
