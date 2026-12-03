#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Format gate for the skill bundle: JSON, YAML shape, frontmatter, links, size rules.

Stdlib only. Exit 0 only when every check passes; write results/format-check.json.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "results", "format-check.json")
INSTALL_DIR = os.path.join(ROOT, "skills")

# Platform packaging rules for the installable skill package.
MAX_FILES = 50
MAX_FILE_BYTES = 500 * 1024
MAX_TOTAL_BYTES = 2 * 1024 * 1024

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, name)
            yield os.path.relpath(full, root).replace("\\", "/"), full


def check_json(checks):
    bad = []
    count = 0
    for rel, full in walk(ROOT):
        if not rel.endswith(".json"):
            continue
        count += 1
        try:
            with open(full, encoding="utf-8") as fh:
                json.load(fh)
        except Exception as exc:
            bad.append("%s: %s" % (rel, exc))
    checks.append({"check": "json-parse", "files": count, "ok": not bad, "problems": bad})


def check_yaml_shape(checks):
    rel = "environment/resources.yaml"
    full = os.path.join(ROOT, rel)
    problems = []
    if not os.path.exists(full):
        problems.append("missing " + rel)
    else:
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        if not text.startswith("#") and not text.startswith("schema:"):
            problems.append("unexpected header")
        for key in ("schema:", "skill:", "runtime:", "files:"):
            if key not in text:
                problems.append("missing key %s" % key.strip(":"))
        if "\t" in text:
            problems.append("tab character (YAML forbids tabs for indentation)")
        try:
            import yaml  # optional
            doc = yaml.safe_load(text)
            if doc.get("schema") != "weekly-skill.resources/1":
                problems.append("schema is %r" % doc.get("schema"))
        except ImportError:
            problems.append("pyyaml absent: structural check only (not a failure)")
    fatal = [p for p in problems if "pyyaml absent" not in p]
    checks.append({"check": "yaml-shape", "file": rel, "ok": not fatal,
                   "problems": problems, "note": "yaml scan is structural without pyyaml"})


def check_frontmatter(checks):
    problems = []
    text = ""
    full = os.path.join(ROOT, "SKILL.md")
    with open(full, encoding="utf-8") as fh:
        text = fh.read()
    if not text.startswith("---\n"):
        problems.append("SKILL.md does not open with ---")
    else:
        fm = text.split("---", 2)[1]
        for key in ("name:", "description:"):
            if key not in fm:
                problems.append("frontmatter missing " + key)
        if "name: academic-language-polish" not in fm:
            problems.append("frontmatter name mismatch")
        if len(fm.split("description:", 1)[-1].strip()) < 80:
            problems.append("description too short to trigger reliably")
    checks.append({"check": "skill-frontmatter", "ok": not problems, "problems": problems})


def check_links(checks):
    problems = []
    scanned = 0
    for rel, full in walk(ROOT):
        if not rel.endswith(".md"):
            continue
        scanned += 1
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        for target in MD_LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean = target.split("#", 1)[0].strip()
            if not clean:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(full), clean))
            if not os.path.exists(resolved):
                problems.append("%s -> %s" % (rel, target))
    checks.append({"check": "markdown-links", "files": scanned, "ok": not problems,
                   "problems": problems})


def check_install_size(checks):
    problems = []
    files = [(rel, full) for rel, full in walk(INSTALL_DIR)] if os.path.isdir(INSTALL_DIR) else []
    total = 0
    biggest = ("", 0)
    for rel, full in files:
        size = os.path.getsize(full)
        total += size
        if size > biggest[1]:
            biggest = (rel, size)
        if size > MAX_FILE_BYTES:
            problems.append("%s is %d B (> %d)" % (rel, size, MAX_FILE_BYTES))
        if os.path.islink(full):
            problems.append("%s is a symlink" % rel)
    if not files:
        problems.append("skills/ install copy is missing")
    if len(files) > MAX_FILES:
        problems.append("%d files (> %d)" % (len(files), MAX_FILES))
    if total > MAX_TOTAL_BYTES:
        problems.append("%d B total (> %d)" % (total, MAX_TOTAL_BYTES))
    checks.append({"check": "install-package-size", "dir": "skills/", "files": len(files),
                   "total_bytes": total, "largest": {"path": biggest[0], "bytes": biggest[1]},
                   "limits": {"files": MAX_FILES, "file_bytes": MAX_FILE_BYTES,
                              "total_bytes": MAX_TOTAL_BYTES},
                   "ok": not problems, "problems": problems})


def check_manifest_paths(checks):
    problems = []
    with open(os.path.join(ROOT, "arm_manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    paths = [manifest.get("environment", {}).get("dependencies", "")]
    paths += [a["path"] for a in manifest.get("execution", {}).get("artifacts", [])]
    paths.append(manifest.get("characterization", {}).get("path", ""))
    paths.append(manifest.get("trace", ""))
    paths.append(manifest.get("entrypoint", ""))
    for rel in [p for p in paths if p]:
        if not os.path.exists(os.path.join(ROOT, rel.replace("/", os.sep))):
            problems.append("arm_manifest references missing " + rel)
    checks.append({"check": "arm-manifest-paths", "ok": not problems, "problems": problems})


def check_trace(checks):
    problems = []
    rows = 0
    last = 0
    with open(os.path.join(ROOT, "trace", "trace.jsonl"), encoding="utf-8") as fh:
        for no, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            rows += 1
            try:
                row = json.loads(line)
            except Exception as exc:
                problems.append("line %d: %s" % (no, exc))
                continue
            order = row.get("step_order")
            if not isinstance(order, int):
                problems.append("line %d: step_order not int" % no)
            elif order <= last:
                problems.append("line %d: step_order %d not increasing" % (no, order))
            else:
                last = order
            for key in ("step_type", "title"):
                if key not in row:
                    problems.append("line %d: missing %s" % (no, key))
    checks.append({"check": "trace-format", "rows": rows, "ok": not problems,
                   "problems": problems})


def check_text_hygiene(checks):
    problems = []
    for rel, full in walk(ROOT):
        try:
            with open(full, "rb") as fh:
                raw = fh.read()
        except OSError as exc:
            problems.append("%s: %s" % (rel, exc))
            continue
        if raw.startswith(b"\xef\xbb\xbf"):
            problems.append(rel + ": UTF-8 BOM")
        if b"\x00" in raw and not rel.endswith((".zip", ".png")):
            problems.append(rel + ": NUL byte (binary in text tree)")
        if rel.endswith((".md", ".py", ".json", ".yaml", ".txt")):
            try:
                raw.decode("utf-8")
            except UnicodeDecodeError:
                problems.append(rel + ": not valid UTF-8")
    checks.append({"check": "text-hygiene", "ok": not problems, "problems": problems})


def main():
    checks = []
    check_json(checks)
    check_yaml_shape(checks)
    check_frontmatter(checks)
    check_links(checks)
    check_install_size(checks)
    check_manifest_paths(checks)
    check_trace(checks)
    check_text_hygiene(checks)

    failures = [c for c in checks if not c["ok"]]
    for c in checks:
        print("%-24s %s" % (c["check"], "ok" if c["ok"] else "FAIL"))
        for p in c["problems"]:
            print("    -", p)

    report = {"result": "PASS" if not failures else "FAIL", "checks": checks,
              "failures": len(failures)}
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("FORMAT RESULT:", report["result"])
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
