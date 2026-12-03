# 测试与证据（Tests）

所有文本均为**合成**，用于证明"能改对"与"能拦住改坏"，不是正式评测案例。

## 运行

```bash
python3 tests/run_tests.py
```

期望：`53 checks, 0 failed` → `ALL CHECKS PASSED`。

对照实验：

```bash
python3 tests/compare_conditions.py
```

输出 `tests/comparison.json` 与 `tests/comparison.md`。

## 覆盖内容

| 组 | 检查 | 证明什么 |
|---|---|---|
| 合成案例 | `case-a-abstract`（英文摘要）、`case-b-terminology`（中文学位论文）、`case-c-translationese`（中译英基金） | 三种文体都能交付 `status=success`、contract 齐全、自检通过 |
| 种子缺陷 A | 改数字 `4.2→4.5`、引用 `[12]→[13]`、`may improve→demonstrates` | `number-changed`、`citation-changed`、`hedge-strength` |
| 种子缺陷 B | 把 `卷积神经网络` 改回 `卷积网` | `terminology-drift` |
| 种子缺陷 C | `is expected to→will`；`have been completed→will be completed` | `hedge-strength`、`tense-shift` |
| 声明式改动 | `will` + `hedge_change{2→0, note}` | 声明后不再误报，进入 `hedge_changes` |
| 公式保护 | 改 `$E=mc^2$`、改 `$$...$$` 块 | `math-changed`、`protected-block-modified` |
| 边界用例 | 展示性动词（Figure 2 shows→presents）、`without≈in the absence of`、`some≈a subset of`、ID 归一、类型同义词、术语词边界（CNN vs CNNs） | 合法编辑不被误报 |
| 容错 | `edits.json` 数组、空 revised + no-change、坏 id | 真实 agent 输出常见变体可运行 |
| 确定性 | 同一输入跑两次 intake | 句子切分逐字节一致 |
| 诚实失败 | 无正文的 case | intake 退出码 2，最终 `status=unable`，不编造 |
| 骨架 | `seed_edits` 覆盖全部句子 | 长文不漏句 |

## 对照实验（模拟基线，非模型实跑）

`compare_conditions.py` 把正确编辑按"流畅改写"的典型失败模式改写，再用同一审计器比较：

| fixture | Skill blocking | 模拟基线 blocking | 基线问题 |
|---|---|---|---|
| case-a-abstract | 0 | 4 | 强度升级、因果、数字、引用 |
| case-b-terminology | 0 | 2 | 术语漂移（另 2 条 type-mismatch 提示） |
| case-c-translationese | 0 | 2 | 完成态→计划、预期→承诺 |

说明：基线是**种子缺陷模拟**，不是某个真实模型/基础 Agent 的实跑结果，也不代表官方评分。
它的用途是证明审计对题面点名的失败模式有区分力，且任何第三方都能复跑。

## 为什么这些检查值钱

基础 Agent 在润色任务上最常见的 7 个失败点，本套测试都用"种子缺陷"复现：

1. 整段重写导致限定词消失 → 强度审计。
2. 顺手改数字/百分比 → 数字多重集比较。
3. 引用编号漂移 → 引用多重集比较。
4. 术语跨节漂移 → 术语表 + 变体扫描。
5. 把已完成写成将开展 → 完成态/未来态检测。
6. 只给改后全文、没有逐句记录 → 覆盖检查 + 机械拼装。
7. 用"更地道"当理由 → review.py + 理由校验。

## 文件

```
tests/fixtures/case-a-abstract/        case.json, task.md, good.edits.jsonl, good.terms.json
tests/fixtures/case-b-terminology/     同上
tests/fixtures/case-c-translationese/  同上
tests/run_tests.py                     53 项检查
tests/compare_conditions.py            对照实验
tests/comparison.md / .json            对照结果
```

`good.*` 是该合成文本的**正确润色记录**，用于回归，不是正式案例答案。
