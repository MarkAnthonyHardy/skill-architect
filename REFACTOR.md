# How to split a large skill

Read when: splitting a large SKILL.md, or tidying an existing skill.

The aim is a short router plus on-demand files, with no rule lost.

## Steps
1. **Back up** the whole skill folder to a timestamped directory outside any
   skills folder, for example `~/.claude/backups-pre-trim/<skill>-<timestamp>/`.
2. **Sort every section** into one of three places:
   - Stays in SKILL.md: the workflow every run needs, plus the routing table.
   - A new reference file: a branch of work (a role, a rare case, a long
     standard, a tool guide) that only some runs will read.
   - Deleted only if it explains something Claude already knows, or duplicates
     a rule that already has a home. When in doubt, move it, do not drop it.
3. **Move text verbatim** into the new files, then tighten wording if needed.
   Put a "read when" line at the top of each file, and a matching row in the
   SKILL.md routing table.
4. **Keep links one level deep.** SKILL.md must link every reference file. A
   reference file may point back at SKILL.md, but it must not be the only path
   to a third file.
5. **Move `.bak` files** to `~/.claude/skills-archive/<skill-name>/`.
6. **Lint**, then **verify**: every paragraph of the backup still appears, in
   meaning, in SKILL.md or a reference file. A short search for distinctive
   phrases from the backup is enough. If one is missing, put it back.

## Example: Longevity (26 Nov 2026)

Before the split, `SKILL.md` was 92 lines (about 5.3 KB) and mixed the core
loop with zones, handover, dry-run, coordinator, worker-brief and tool-flag
detail. After:

- `SKILL.md` is 42 lines: the loop every session needs, plus a routing table.
- `ZONES.md`, `DRYRUN.md`, `HANDOVER.md`, `COORDINATOR.md`, `WORKER_BLOCK.md`
  and `PACE.md` each hold one branch, loaded only when the table says so.
- No rule was dropped; each block was moved and then shortened in place.

The same pattern was used on `atlas-parallel-jobs`: `SKILL.md` went from 82
lines (about 14 KB) to 31 lines (about 3 KB), with coordinator flow and
standards moved to `COORDINATOR.md` and `STANDARDS.md`.

A worker that only needs the brief now loads a few thousand tokens instead of
the whole skill. That is the test of a good split: a typical run reads the
router and at most one reference file.
