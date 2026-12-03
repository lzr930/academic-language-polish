# 原文 → 改文示意（EXAMPLE）

> 以下均为**示意**，用来说明"最小编辑 + 逐句留痕"的写法。文本为合成示例，
> 不是任何正式评测案例的答案。数值/引用仅示范保护规则。

## 1. 主谓一致（grammar）

- 原文：`The results of the trial suggests that the intervention may reduce pain.`
- 改文：`The results of the trial suggest that the intervention may reduce pain.`
- 类型：`grammar`
- 理由：`results` 为复数 → `suggest`；`may` 保留，未升级为 `will`。
- 审计：engine 发现 `suggests→suggest` 不涉及数字/引用/强度，通过。

## 2. 限定强度保持（no-change 也是结果）

- 原文：`These findings may suggest that X is associated with Y.`
- 改文：`These findings may suggest that X is associated with Y.`
- 类型：`no-change`
- 理由：`may`(2) + `suggest`(3) + `associated with`(3) 已是稳妥限定；改写会升级或降级。
- 常见错误：改成 `These findings demonstrate that X causes Y`（5 级 + 因果，双重违规）。

## 3. 相关 ≠ 因果（clarity/usage）

- 原文：`Higher intake was associated with lower risk, which indicates that intake causes protection.`
- 改文：`Higher intake was associated with lower risk, which suggests that intake may be protective.`
- 类型：`usage`
- 理由：后半句原文把相关升级为因果（`indicates ... causes`）；改回 `suggests ... may be`，
  与前半句的 `associated with` 一致。注意：若无作者确认，不能反向把 3 级改成 5 级。
- 审计：`causal-direction` 通过（原句因果→改后相关需声明；此例应保留原句或声明）。

> 说明：第 3 例展示的是"改写后降低了强度"，也必须避免；正确做法是**保留原句**
> （`associated with` 与 `indicates causes` 本身矛盾，属于作者内容问题，不是语言润色能解决的），
> 或在 `uncertainties` 指出矛盾，而不是擅自降级。

## 4. 术语统一（terminology）

- 原文（同一稿不同段）：`卷积神经网络` / `卷积网` / `CNN 模型`
- 冻结：`final = 卷积神经网络`，`variants = [卷积网, CNN模型]`
- 改文：三处统一为 `卷积神经网络`（首现如需缩写写 `卷积神经网络（CNN）`）。
- 类型：`terminology`
- 理由：同一概念三种写法；按原文多数派冻结为全称。
- 审计：`terminology-drift` 要求改后正文不再出现 variants。

## 5. 直译腔（translationese）

- 原文：`In order to solve the problem of low efficiency, we carry out the research on a new method.`
- 改文：`To address the low efficiency, we investigate a new method.`
- 类型：`translationese`
- 理由：`in order to` 冗余；`carry out the research on` 是"开展研究"的直译，改直接动词。
- 不改：`low efficiency` 的具体数值/对象；不新增"significantly"。

## 6. 中文名物化（clarity）

- 原文：`我们对实验数据进行了分析，结果表明该方法具有较高的精度。`
- 改文：`我们分析了实验数据，结果表明该方法精度较高。`
- 类型：`clarity`
- 理由：`对…进行了分析` → `分析了`；`具有较高的精度` → `精度较高`。
- 不改：`表明` 的 4 级强度；`较高` 不改成"最高"。

## 7. 否定范围（no-change 或显式声明）

- 原文：`The intervention did not increase adverse events (3 vs 2, p = 0.41).`
- 改文：`The intervention did not increase adverse events (3 vs 2, p = 0.41).`
- 类型：`no-change`
- 理由：否定 + 数值 + p 值都受保护；改写成 `decreased adverse events` 会反转结论。

## 8. 量词（no-change）

- 原文：`Few studies have examined this effect in older adults.`
- 改文：`Few studies have examined this effect in older adults.`
- 类型：`no-change`
- 理由：`few` 是量级限定；改成 `several` 会扩大文献范围。

## 9. 完成态 vs 计划态（register）

- 原文：`We have completed the preliminary experiments.`
- 改文：`The preliminary experiments have been completed.`
- 类型：`clarity`（被动化仅为明确主语；完成态保留）
- 理由：`have completed` → `have been completed` 仍是完成态；不能改成 `will be completed`。
- 审计：`tense-shift` 通过；若改成 `will` 会报 high。

## 10. 有意改变必须声明（hedge_change）

- 原文：`This project is expected to provide a new route.`
- 改文：`This project will provide a new route.`
- 类型：`register`
- 理由：作者要求从"预期"改为"承诺"（需作者确认）。
- 声明：`"hedge_change":{"from_level":2,"to_level":0,"note":"作者邮件确认"}`
- 审计：声明后进入 `hedge_changes`，不再判违规；未声明则 `hedge-strength` high。

## 11. 数据/引用保护（format）

- 原文：`The error rate was 0. 03 in 12 of 48 samples [7].`
- 改文：`The error rate was 0.03 in 12 of 48 samples [7].`
- 类型：`format`
- 理由：仅删除数字中的多余空格；`0.03`、`12`、`48`、`[7]` 数值与引用未变。
- 审计：`number-changed` 通过（归一化后相同），`citation-changed` 通过。

## 12. 纯问答不触发（do not rewrite）

- 用户：`这段的 p = 0.03 是什么意思？`
- 正确：直接解释 p 值的含义，**不改写原文**。
- 错误：顺手把段落润色一遍，并声称"已优化"。

## 使用提示

- 每改一句，问三个问题：强度变了吗？信息量变了吗？回译还是同一句吗？
- 拿不准就 `no-change`，并在 `uncertainties` 提出需要作者确认的点。
- 任何有意改变都要写 `hedge_change` / `semantic_changes`，让第三方能判断"该不该改"。
