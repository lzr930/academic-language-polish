#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bundle validator / entrypoint for the 写作02 Skill submission.

Checks the installed skill package and runs its regression suite, then writes a
short run log. Exit 0 only when the package is structurally valid and all tests
pass.
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "results", "run.log")

REQUIRED = [
    "SKILL.md",
    "README.md",
    "references/workflow.md",
    "references/hedge-strength.md",
    "references/terminology-governance.md",
    "scripts/intake.py",
    "scripts/audit.py",
    "scripts/assemble.py",
    "scripts/selfcheck.py",
    "assets/glossary-seed.json",
    "tests/run_tests.py",
]


def main():
    lines = ["skill package validation", "root=%s" % ROOT]
    problems = []

    for rel in REQUIRED:
        path = os.path.join(ROOT, rel)
        ok = os.path.exists(path)
        lines.append("%-42s %s" % (rel, "ok" if ok else "MISSING"))
        if not ok:
            problems.append(rel)

    skill_md = os.path.join(ROOT, "SKILL.md")
    if os.path.exists(skill_md):
        text = open(skill_md, encoding="utf-8").read()
        if not text.startswith("---"):
            problems.append("SKILL.md frontmatter")
            lines.append("SKILL.md frontmatter: missing")
        else:
            fm = text.split("---", 2)[1]
            for key in ("name:", "description:"):
                if key not in fm:
                    problems.append("SKILL.md " + key)
            lines.append("SKILL.md frontmatter: checked")

    if not problems:
        lines.append("running regression suite ...")
        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "tests", "run_tests.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        lines.extend(output.splitlines())
        lines.append("test exit code: %d" % proc.returncode)
        if proc.returncode != 0:
            problems.append("tests")
    else:
        lines.append("skipped tests because the package is incomplete")

    lines.append("RESULT: %s" % ("PASS" if not problems else "FAIL: " + ", ".join(problems)))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[-6:]))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
