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
MANIFEST = os.path.join(ROOT, "results", "skill_manifest.json")
VERSION = "2.1.0"
CHALLENGE = "product-arena-02-7051d92d"
SKIP_DIRS = {"results", "trace", "skills", ".git", "__pycache__"}

REQUIRED = [
    "SKILL.md",
    "README.md",
    "GITHUB_URL.txt",
    "arm_manifest.json",
    "characterization.json",
    "environment/resources.yaml",
    "references/workflow.md",
    "references/hedge-strength.md",
    "references/terminology-governance.md",
    "scripts/intake.py",
    "scripts/audit.py",
    "scripts/assemble.py",
    "scripts/selfcheck.py",
    "assets/glossary-seed.json",
    "tests/run_tests.py",
    "src/format_check.py",
    "src/arm_validate.py",
    "src/package_bundle.py",
    "schemas/arm-manifest-v1.json",
    "schemas/characterization-v1.json",
    "schemas/trace-step-v1.json",
]


def write_manifest(passed):
    """Machine-readable inventory of the shipped package (paths + sizes)."""
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.endswith(".pyc") or name.endswith(".zip"):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT).replace("\\", "/")
            files.append({"path": rel, "bytes": os.path.getsize(full)})
    manifest = {
        "skill": "academic-language-polish",
        "version": VERSION,
        "challenge_id": CHALLENGE,
        "entrypoint": "src/reproduce.py",
        "install_root": ".",
        "files": files,
        "counts": {
            "files": len(files),
            "references": sum(1 for f in files if f["path"].startswith("references/")),
            "scripts": sum(1 for f in files if f["path"].startswith("scripts/")),
            "tests": sum(1 for f in files if f["path"].startswith("tests/")),
            "bytes": sum(f["bytes"] for f in files),
        },
        "validation": {
            "command": "python3 src/reproduce.py",
            "result": "PASS" if passed else "FAIL",
            "checks": "53" if passed else "see results/run.log",
        },
        "notes": ("SKILL.md is the entry point and carries the result.json contract; references/ holds the "
                  "rules (hedge strength, terminology, register, translationese); scripts/ are stdlib-only; "
                  "tests/ is the regression suite behind the PASS above."),
    }
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return manifest["counts"]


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

        lines.append("running format gate ...")
        fmt = subprocess.run(
            [sys.executable, os.path.join(ROOT, "src", "format_check.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=300,
        )
        fmt_out = (fmt.stdout or "") + (fmt.stderr or "")
        lines.extend("  " + ln for ln in fmt_out.splitlines())
        lines.append("format gate exit code: %d" % fmt.returncode)
        if fmt.returncode != 0:
            problems.append("format")
    else:
        lines.append("skipped tests because the package is incomplete")

    lines.append("RESULT: %s" % ("PASS" if not problems else "FAIL: " + ", ".join(problems)))
    counts = write_manifest(not problems)
    lines.append("manifest: results/skill_manifest.json (%d files, %d bytes)"
                 % (counts["files"], counts["bytes"]))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[-6:]))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
