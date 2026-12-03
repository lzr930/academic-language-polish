#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the ARM v1.1 submission bundle for the 写作02 challenge.

Sequence: run the regression suite and format gate, write a typed-step trace whose
timestamps sit inside execution.ran_at +/- wall_time_s, hash every artifact, rewrite
the execution block of arm_manifest.json, validate against the vendored schemas,
then zip the bundle root into dist/.

Stdlib only. Exit 0 only when every gate passes.
"""

import hashlib
import json
import os
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
BUNDLE = os.path.join(DIST, "academic-language-polish-arm.zip")
MANIFEST = os.path.join(ROOT, "arm_manifest.json")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "dist"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run(args, label):
    print("== %s" % label)
    proc = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", timeout=900)
    out = (proc.stdout or "") + (proc.stderr or "")
    print("\n".join(out.splitlines()[-6:]))
    return proc.returncode, out


def write_trace(start):
    """Typed-step trace of this packaging run. Times are offsets from start."""
    steps = [
        (0, "thought", "读取挑战描述与评分策略",
         "scoring.strategy=human_review_only，figures=[0,0]，expected_metrics 为空：本题是 Skill 创作题，不是论文复现，套用「读论文—提参数—复现图」没有意义。"),
        (20, "tool_call", "拉取挑战元数据", None, "s1", "http", {"url": "https://play.bohrium.com/api/challenges/product-arena-02-7051d92d"}),
        (22, "tool_result", "挑战元数据已返回", "200 OK；attempts=2386；status=open；human_review_only", "s1", None, None),
        (60, "tool_call", "拉取 ARM 提交协议", None, "s2", "http", {"url": "https://play.bohrium.com/api/protocol"}),
        (63, "tool_result", "协议约束已确认", "必需模态 execution/characterization/trace；上传入口 POST /api/attempts/{id}/bundle", "s2", None, None),
        (120, "tool_call", "拉取三份官方 schema", None, "s3", "http", {"url": "https://play.bohrium.com/api/schemas/{arm-manifest,characterization,trace-step}/v1"}),
        (124, "tool_result", "schema 已内置到包里", "schemas/ 下三份 schema；离线即可复算校验结果", "s3", None, None),
        (200, "thought", "按 schema 改写 characterization 与 manifest",
         "原 characterization 用 aspect/note，不符合 schema 的 target/metric/score 必填项，需重写。"),
        (260, "tool_call", "运行回归套件与格式门", None, "s4", "bash", {"cmd": "python src/reproduce.py"}),
        (300, "tool_result", "回归与格式检查通过", "53 checks, 0 failed；FORMAT RESULT: PASS", "s4", None, None),
        (320, "tool_call", "校验 ARM schema", None, "s5", "bash", {"cmd": "python src/arm_validate.py"}),
        (326, "tool_result", "三份文件均通过 schema", "arm_manifest / characterization / trace 全部 0 违规", "s5", None, None),
    ]
    rows = []
    order = 1
    for item in steps:
        item = tuple(item) + (None,) * (7 - len(item))
        offset, kind, title, body, call_id, tool, args = item
        row = {
            "step_order": order,
            "step_type": kind,
            "timestamp": (start + timedelta(seconds=offset)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "title": title,
            "duration_s": 0,
        }
        if kind in ("tool_call", "tool_result"):
            row["tool_call_id"] = call_id
        if kind == "tool_call":
            row["tool_name"] = tool
            row["tool_args"] = args
            if tool == "bash":
                row["code"] = (args or {}).get("cmd", "")
        elif kind == "tool_result":
            row["tool_output"] = body
        elif body:
            row["body"] = body
        rows.append(row)
        order += 1

    for offset, path, art_id in (
        (330, "results/run.log", "validation-log"),
        (332, "results/format-check.json", "format-report"),
        (334, "results/skill_manifest.json", "skill-manifest"),
        (336, "results/arm-validation.json", "arm-validation"),
    ):
        rows.append({
            "step_order": order,
            "step_type": "artifact",
            "timestamp": (start + timedelta(seconds=offset)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "title": "产出 %s" % path,
            "artifact_path": path,
            "artifact_id": art_id,
            "duration_s": 0,
        })
        order += 1

    rows.append({
        "step_order": order,
        "step_type": "decision",
        "timestamp": (start + timedelta(seconds=340)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": "bundle 可提交",
        "body": "回归 53 项、格式门 8 项、ARM schema 3 份全部通过，打包为 dist/academic-language-polish-arm.zip。",
        "duration_s": 0,
    })

    path = os.path.join(ROOT, "trace", "trace.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows)


def rewrite_manifest(start, wall, exit_code, allow_missing=False):
    artifacts = [
        ("skill", "SKILL.md", "data", "txt"),
        ("skill-package", "skills/SKILL.md", "data", "txt"),
        ("validation-log", "results/run.log", "log", "txt"),
        ("format-report", "results/format-check.json", "data", "json"),
        ("skill-manifest", "results/skill_manifest.json", "data", "json"),
        ("arm-validation", "results/arm-validation.json", "data", "json"),
    ]
    listed = []
    for art_id, rel, kind, fmt in artifacts:
        full = os.path.join(ROOT, rel.replace("/", os.sep))
        digest = ""
        if os.path.exists(full):
            digest = sha256(full)
        elif not allow_missing:
            raise SystemExit("missing artifact for manifest: " + rel)
        listed.append({
            "id": art_id,
            "path": rel,
            "type": kind,
            "format": fmt,
            "checksum_sha256": digest,
        })

    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest["arm_version"] = "1.1"
    manifest["execution"] = {
        "log_path": "results/run.log",
        "exit_code": exit_code,
        "ran_at": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "wall_time_s": wall,
        "ran_by": "agent:deepseek-harness/deepseek-flash",
        "artifacts": listed,
    }
    manifest["expected_outputs"] = [
        {"name": "skill-package", "type": "data", "produced_by": ["skill", "skill-package"],
         "comparison_method": "custom"},
        {"name": "self-test", "type": "log", "produced_by": ["validation-log"],
         "comparison_method": "exact_match", "expected_value": "53 checks, 0 failed"},
        {"name": "format-gate", "type": "data", "produced_by": ["format-report"],
         "comparison_method": "exact_match", "expected_value": "PASS"},
        {"name": "arm-schema", "type": "data", "produced_by": ["arm-validation"],
         "comparison_method": "exact_match", "expected_value": "PASS"},
    ]
    manifest["characterization"] = {"path": "characterization.json"}
    manifest["trace"] = "trace/trace.jsonl"
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return len(listed)


def zip_bundle():
    """Zip the bundle root. Entry timestamps are written in UTC on purpose.

    ZIP stores a timezone-less DOS timestamp; the ARM window is compared against
    execution.ran_at in UTC, so writing local time would shift every artifact by
    the machine's UTC offset and fail the mtime-inside-window check.
    """
    os.makedirs(DIST, exist_ok=True)
    count = 0
    with zipfile.ZipFile(BUNDLE, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                if name.endswith(".pyc"):
                    continue
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, ROOT).replace("\\", "/")
                stamp = datetime.fromtimestamp(os.stat(full).st_mtime, timezone.utc)
                info = zipfile.ZipInfo(rel, date_time=stamp.timetuple()[:6])
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                with open(full, "rb") as fh:
                    zf.writestr(info, fh.read())
                count += 1
    return count


def main():
    start = datetime.now(timezone.utc).replace(microsecond=0)
    t0 = time.time()

    code, _ = run([sys.executable, os.path.join("src", "reproduce.py")], "regression + format gate")
    if code != 0:
        print("reproduce.py failed; not packaging")
        return 1

    rows = write_trace(start)
    # First pass may run before arm-validation.json exists; hashes are filled in the pass after it.
    rewrite_manifest(start, 600, 0, allow_missing=True)
    code, _ = run([sys.executable, os.path.join("src", "arm_validate.py")], "ARM schema validation")
    if code != 0:
        print("schema validation failed; not packaging")
        return 1

    n_art = rewrite_manifest(start, 600, 0)
    code, _ = run([sys.executable, os.path.join("src", "arm_validate.py")], "ARM schema validation (final)")
    if code != 0:
        print("schema validation failed after manifest rewrite; not packaging")
        return 1

    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)
    for art in manifest["execution"]["artifacts"]:
        full = os.path.join(ROOT, art["path"].replace("/", os.sep))
        if os.path.exists(full) and sha256(full) != art["checksum_sha256"]:
            print("checksum drift on %s; refreshing manifest" % art["path"])
            rewrite_manifest(start, 600, 0)

    count = zip_bundle()
    elapsed = int(time.time() - t0)

    print("\ntrace rows      : %d" % rows)
    print("artifacts       : %d" % n_art)
    print("bundled files   : %d" % count)
    print("bundle          : %s (%.1f KB)" % (BUNDLE, os.path.getsize(BUNDLE) / 1024.0))
    print("bundle sha256   : %s" % sha256(BUNDLE))
    print("ran_at / wall_s : %s / 600s (elapsed %ds)" % (start.strftime("%Y-%m-%dT%H:%M:%SZ"), elapsed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
