# Changelog

## 2.1.0 — 2026-12-03

- 新增 `scripts/review.py`：编辑质量复审（空泛理由、过度改写、风格漏改、术语表缺失）。
- 新增 `tests/compare_conditions.py`：Skill vs 模拟流畅改写基线的对照实验（明确标注为模拟）。
- 容错：edits.json 数组、ID 归一（3-2 / 3.2 / P3_S2）、类型同义词、术语词边界、坏行提示。
- 误报治理：Figure/Table 展示性动词不再计入限定强度；否定/量词同义（without≈in the absence of、
  some≈a subset of）；完成态补主动语态。
- intake 增加 `style_flags`，审计提示"原句风格缺陷改后仍在"。
- 新增方向反转检测（increase/decrease、effective/ineffective、提高/降低等），可声明豁免。
- 契约与输入容错：中文 contract 字段、`{"name":...}` 字段数组、短文本、列表型 case.json、
  edits 的 text/new_text、explanation、sentence_id 等别名。
- 文档：8 步流程、每批 15–25 句、复审步骤与对照实验说明。

## 2.0.0 — 2026-12-03

重构为"双通道 + 可执行审计"的 Skill 包。

新增：
- `scripts/`：intake / seed_edits / merge_edits / audit / assemble / selfcheck / polishlib。
- 确定性守恒审计：数字、单位、引用、图表/章节指向、公式、限定强度、因果方向、
  否定、量词、完成态 vs 计划态、术语漂移、覆盖、理由质量。
- 术语表驱动全篇一致性回扫（`terms.json` + variants）。
- 正文由 `edits.jsonl` 机械拼装，保证原文—改文对照一致。
- `assets/glossary-seed.json`（44 术语 + 17 短语）、`assets/style-rules.json`（18 规则）。
- `tests/`：3 组合成文本 + 38 项自检（含种子缺陷、确定性、诚实失败）。
- 文档：workflow、minimal-edit-policy、hedge-strength、terminology-governance、
  register-guide、translationese-catalog、output-contract、case-intake、quality-rubric。
- 输入适配：未知 case.json 结构、GB18030/BOM、Markdown/LaTeX、DOCX、PDF、混排。

变更：
- `result.json` 增加 `audit`、`contract`、`source_span`、`semantic_changes`、`runtime`。
- 状态判定与审计绑定：有 blocking 不得写 success。

## 1.x — 早期版本

- 单文件 SKILL.md + 少量 references；只有提示词规则，无脚本校验、无测试。
