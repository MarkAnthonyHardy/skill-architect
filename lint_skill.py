#!/usr/bin/env python3
"""Lint a Claude skill folder for progressive-disclosure rules."""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

LIMIT_DESC = 1024
LIMIT_SKILL_LINES = 150
WARN_SKILL_LINES = 80
ALLOW_MD = {
    "LICENSE",
    "LICENSE.md",
    "README",
    "README.md",
    "SOURCE.md",
    "CHANGELOG.md",
    "NOTICE",
    "NOTICE.md",
}
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.S)
FIRST_PERSON_RE = re.compile(
    r"(?i)(?:^|\s)(?:I(?:'m|'ll|'ve)|I\s+(?:am|can|will|help))\b"
)
YOU_CAN_USE_RE = re.compile(r"(?i)\byou can use this\b")
WHEN_RE = re.compile(r"(?i)\bwhen(?:ever)?\b")
BAK_RE = re.compile(r"\.bak($|[.-])")
READ_WHEN_RE = re.compile(r"(?i)^(?:#+\s*)?read when\b", re.M)


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    rest = text[3:]
    if rest.startswith("\n"):
        rest = rest[1:]
    end = rest.find("\n---")
    if end < 0:
        return None, text
    fm_text = rest[:end]
    body = rest[end + 4:]
    if body.startswith("\n"):
        body = body[1:]
    data = {}
    key = None
    for line in fm_text.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2)
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            data[key] = val
        elif key and (line.startswith("  ") or line.startswith("\t")):
            data[key] = (data.get(key, "") + " " + line.strip()).strip()
    return data, body


def local_targets(md: str):
    md = FENCE_RE.sub("", md)
    out = []
    for m in LINK_RE.finditer(md):
        raw = m.group(2).strip().strip("<>")
        raw = raw.split()[0].strip('"').strip("'") if raw else raw
        if raw.startswith(("#", "http://", "https://", "mailto:")):
            continue
        path, _, _anchor = raw.partition("#")
        if path:
            out.append(path)
    return out


def is_one_level(path: str) -> bool:
    p = path.replace("\\", "/")
    if p.startswith("./"):
        p = p[2:]
    if p.startswith("../") or p.startswith("/") or "/" in p:
        return False
    return bool(p)


def norm(path: str) -> str:
    p = path.replace("\\", "/")
    if p.startswith("./"):
        p = p[2:]
    return p


def lint(skill_dir: Path):
    findings = []
    skill_dir = skill_dir.resolve()
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return "FAIL", [("FAIL", "no SKILL.md in %s" % skill_dir)]

    text = skill_md.read_text(encoding="utf-8")
    fm, _body = parse_frontmatter(text)
    if fm is None:
        findings.append(("FAIL", "SKILL.md is missing YAML frontmatter delimited by ---"))
        fm = {}
    else:
        if not str(fm.get("name", "")).strip():
            findings.append(("FAIL", "frontmatter is missing a name"))
        if not str(fm.get("description", "")).strip():
            findings.append(("FAIL", "frontmatter is missing a description"))
        if str(fm.get("name", "")).strip() and str(fm.get("description", "")).strip():
            findings.append(("OK", "frontmatter has name and description"))

    name = str(fm.get("name", "")).strip()
    if name and name != skill_dir.name:
        findings.append(
            ("WARN", "frontmatter name %r does not match folder name %r" % (name, skill_dir.name))
        )

    desc = str(fm.get("description", "")).strip()
    if desc:
        n = len(desc)
        if n > LIMIT_DESC:
            findings.append(("FAIL", "description is %d characters (limit %d)" % (n, LIMIT_DESC)))
        else:
            findings.append(("OK", "description is %d characters (limit %d)" % (n, LIMIT_DESC)))
        if FIRST_PERSON_RE.search(desc):
            findings.append(
                (
                    "FAIL",
                    "description looks first-person; write it in the third person (what it does, not 'I can…')",
                )
            )
        else:
            findings.append(("OK", "description is third person"))
        if not WHEN_RE.search(desc):
            findings.append(("WARN", "description has no 'when' clause for trigger words"))
        if YOU_CAN_USE_RE.search(desc):
            findings.append(
                ("WARN", "description addresses the user as 'you can use this'; prefer third person")
            )

    lines = len(text.splitlines())
    if lines > LIMIT_SKILL_LINES:
        findings.append(("FAIL", "SKILL.md has %d lines (limit %d)" % (lines, LIMIT_SKILL_LINES)))
    elif lines > WARN_SKILL_LINES:
        findings.append(
            ("WARN", "SKILL.md has %d lines (aim for 40–60, limit %d)" % (lines, LIMIT_SKILL_LINES))
        )
    else:
        findings.append(("OK", "SKILL.md has %d lines" % lines))

    bak = []
    for p in skill_dir.rglob("*"):
        if p.is_file() and BAK_RE.search(p.name):
            bak.append(p.relative_to(skill_dir).as_posix())
    if bak:
        findings.append(
            (
                "FAIL",
                ".bak file(s) in the skill folder (move to ~/.claude/skills-archive/): "
                + ", ".join(sorted(bak)),
            )
        )
    else:
        findings.append(("OK", "no .bak files"))

    linked = []
    for rel in local_targets(text):
        reln = norm(rel)
        if not is_one_level(rel):
            findings.append(("FAIL", "SKILL.md link is not one level deep: %s" % rel))
            continue
        target = skill_dir / reln
        if not target.exists():
            findings.append(("FAIL", "SKILL.md links to missing file: %s" % rel))
        else:
            if reln not in linked:
                linked.append(reln)

    for rel in linked:
        if not rel.lower().endswith(".md"):
            continue
        dest_text = (skill_dir / rel).read_text(encoding="utf-8")
        in_table = bool(
            re.search(r"\|[^\n]*\[[^\]]*\]\(" + re.escape(rel) + r"\)", text)
            or re.search(r"\|[^\n]*\[[^\]]*\]\(\./" + re.escape(rel) + r"\)", text)
        )
        in_file = bool(READ_WHEN_RE.search(dest_text))
        if not in_table and not in_file:
            findings.append(
                (
                    "WARN",
                    "%s has no 'read when' line and is not in the SKILL.md routing table" % rel,
                )
            )
        for rel2 in local_targets(dest_text):
            rel2n = norm(rel2)
            if rel2n.lower() == "skill.md":
                continue
            if not is_one_level(rel2):
                findings.append(("WARN", "%s links deeper than one level: %s" % (rel, rel2)))
                continue
            t2 = skill_dir / rel2n
            if not t2.exists():
                findings.append(("FAIL", "%s links to missing file: %s" % (rel, rel2)))
            elif rel2n not in linked:
                findings.append(
                    (
                        "FAIL",
                        "%s links to %s, which SKILL.md does not link; keep references one level deep (link it from SKILL.md too, or fold it in)"
                        % (rel, rel2),
                    )
                )

    if any(lvl == "FAIL" and "link" in msg.lower() for lvl, msg in findings):
        pass
    else:
        findings.append(("OK", "links are one level deep and exist"))

    for p in sorted(skill_dir.glob("*.md")):
        if p.name in ALLOW_MD or p.name == "SKILL.md":
            continue
        if p.name not in linked:
            findings.append(
                ("WARN", "orphan markdown file not linked from SKILL.md: %s" % p.name)
            )

    seen = set()
    unique = []
    for item in findings:
        if item in seen:
            continue
        seen.add(item)
        unique.append(item)
    findings = unique
    levels = {lvl for lvl, _ in findings}
    if "FAIL" in levels:
        status = "FAIL"
    elif "WARN" in levels:
        status = "WARN"
    else:
        status = "PASS"
    return status, findings


def report(skill_dir: Path, status: str, findings) -> None:
    print("%s  %s" % (status, skill_dir))
    for level, msg in findings:
        print("  %s  %s" % (level, msg))


def _write(root: Path, files: dict) -> None:
    for name, content in files.items():
        (root / name).write_text(content, encoding="utf-8")


GOOD = """---
name: demo-skill
description: Tidies widgets into boxes. Use when packing, sorting or labelling widgets.
---

# Demo

Do the work.

## Read only when needed
| When | Read |
|---|---|
| Packing details | [PACK.md](PACK.md) |
"""

PACK = """# Pack

Read when: packing details are needed.

Wrap each widget.
"""


def self_test() -> int:
    failed = 0

    def check(name, builder, expect_status, expect_sub=None):
        nonlocal failed
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "demo-skill"
            root.mkdir()
            builder(root)
            status, findings = lint(root)
            msgs = " | ".join(m for _, m in findings)
            ok = status == expect_status
            if expect_sub and expect_sub.lower() not in msgs.lower():
                ok = False
            print(("%s  %s (got %s)" % ("OK  " if ok else "FAIL", name, status)))
            if not ok:
                failed += 1
                for level, msg in findings:
                    print("       %s  %s" % (level, msg))

    def good_skill(root):
        _write(root, {"SKILL.md": GOOD, "PACK.md": PACK})

    def first_person(root):
        _write(
            root,
            {
                "SKILL.md": GOOD.replace(
                    "Tidies widgets into boxes.", "I can tidy widgets into boxes."
                ),
                "PACK.md": PACK,
            },
        )

    def long_skill(root):
        _write(root, {"SKILL.md": GOOD + "\n" + ("filler line\n" * 150), "PACK.md": PACK})

    def missing_link(root):
        _write(root, {"SKILL.md": GOOD})

    def bak_file(root):
        _write(root, {"SKILL.md": GOOD, "PACK.md": PACK, "SKILL.md.bak-20261126": "old\n"})

    def deep_link(root):
        _write(
            root,
            {
                "SKILL.md": GOOD,
                "PACK.md": PACK + "\nSee [DEEP.md](DEEP.md).\n",
                "DEEP.md": "# Deep\n\nsecret\n",
            },
        )

    def no_frontmatter(root):
        _write(root, {"SKILL.md": "# Demo\n\nHello.\n"})

    def no_when(root):
        _write(
            root,
            {
                "SKILL.md": GOOD.replace(
                    " Use when packing, sorting or labelling widgets.", ""
                ),
                "PACK.md": PACK,
            },
        )

    check("healthy skill passes", good_skill, "PASS")
    check("first-person description fails", first_person, "FAIL", "first-person")
    check("over-limit SKILL.md fails", long_skill, "FAIL", "150")
    check("missing link fails", missing_link, "FAIL", "missing")
    check("bak file fails", bak_file, "FAIL", ".bak")
    check("second-level-only link fails", deep_link, "FAIL", "one level")
    check("missing frontmatter fails", no_frontmatter, "FAIL", "frontmatter")
    check("description without when warns", no_when, "WARN", "when")
    print("%d failed" % failed if failed else "8 tests passed")
    return 0 if failed == 0 else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint a Claude skill folder for progressive-disclosure rules."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Skill folder (contains SKILL.md). May be given more than once.",
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Run the built-in tests and exit."
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.paths:
        parser.print_help()
        return 2
    worst = 0
    for i, path in enumerate(args.paths):
        if i:
            print()
        status, findings = lint(path)
        report(path, status, findings)
        if status == "FAIL":
            worst = 1
    return worst


if __name__ == "__main__":
    sys.exit(main())
