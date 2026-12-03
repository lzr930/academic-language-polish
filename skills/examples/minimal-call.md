# 最小调用示例（EXAMPLE）

以下为**示例**：输入是合成的演示文本，输出是示意结果，不是任何正式评测案例的答案。

## 1. 输入

`examples/demo-case/case.json`（节选）：

```json
{"case_id":"example-demo-001","text":"Background: Recent studies suggests that cold exposure may improve ...","output_contract":["case_id","status","polished_text","edits","terminology","hedge_changes","uncertainties"]}
```

## 2. 调用

```bash
SKILL_DIR=/skills/weekly-skill
python3 "$SKILL_DIR/scripts/intake.py" --case examples/demo-case/case.json --task examples/demo-case/task.md --work /app/work
cp examples/demo-case/edits.jsonl /app/work/edits.jsonl
python3 "$SKILL_DIR/scripts/audit.py" --work /app/work
python3 "$SKILL_DIR/scripts/assemble.py" --work /app/work --output /app/output
python3 "$SKILL_DIR/scripts/selfcheck.py" --work /app/work --output /app/output
```

（示例省略了 `terms.json`；真实运行应先按 `references/terminology-governance.md` 建表。）

## 3. 示意输出（`/app/output/result.json` 节选）

```json
{
  "case_id": "example-demo-001",
  "status": "success",
  "status_reason": "all 5 sentences covered (1 changed); conservation audit passed with 0 blocking findings",
  "polished_text": "Background: Recent studies suggest that cold exposure may improve ...",
  "edits": [
    {"location": "p1s1", "source_span": [0, 128], "original": "Background: Recent studies suggests ...", "revised": "Background: Recent studies suggest ...", "type": "grammar", "reason": "主谓一致：studies 为复数，suggests 改为 suggest；may 保留。"}
  ],
  "hedge_changes": [],
  "uncertainties": ["None identified; the conservation audit reported no blocking findings."]
}
```

完整示意结果见 `examples/demo-case/expected-result.json`（文件首行标注 EXAMPLE）。
