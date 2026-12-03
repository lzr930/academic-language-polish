# academic-language-polish · 学术语言润色 Skill

面向真实学术文本的可被 Agent 调用的 Skill。核心纪律：**改得对、说得像、没改坏、讲得清**。

- 版本：2.1.0
- 平台槽位：`/skills/weekly-skill`
- 适用：期刊论文、学位论文、基金申请书、英文摘要、审稿回复、会议论文
- 语言：中文、英文、中英混排
- 依赖：Python 3.8+ 标准库；润色本身由加载 Skill 的 LLM 执行

## 1. 它解决什么问题

基础 Agent 润色时最常见的四类事故：

1. **整段重写**：原文的 `may / suggest / associated with` 在改后消失，结论被悄悄加强。
2. **数据被顺手改**：`p = 0.03` 变成 `p = 0.3`、`1.0` 变成 `1`、引用 `[12]` 变成 `[13]`。
3. **术语漂移**：引言叫「卷积神经网络」、方法叫「卷积网」、结果又叫「CNN 模型」。
4. **无法复核**：只给一段"更好的文字"，没有逐句原文/改文/类型/理由。

本 Skill 用**三通道**处理：

- 第一通道（LLM）：按句最小编辑，只改真实缺陷；
- 第二通道（确定性脚本）：逐句比较原文/改文，拦下数字、单位、引用、图表指向、公式、
  限定强度、因果方向、否定、量词、完成态、术语漂移、覆盖缺失；
- 第三通道（`review.py`）：复审"没违规但不该这么改"，如空泛理由、过度改写、风格漏改。

最终正文由逐句改动**机械拼装**，因此"原文—改文对照"天然一致、可逐条复核。

## 2. 目录结构

```text
SKILL.md                          # 入口：触发条件、8 步流程、输出契约、禁止事项
README.md                         # 本文件
GITHUB_URL.txt                    # 仓库地址 + 包内入口文件
arm_manifest.json                 # ARM 清单：入口、依赖、产物、trace 指针
characterization.json             # 能力边界：scope / inputs / outputs / failure modes
environment/
  resources.yaml                  # 评测环境资源声明（Python 版本、依赖、文件清单）
references/                       # 9 份规则文档，改规则即全局生效
  workflow.md                     # 完整流程、分批、质量门、手工降级
  minimal-edit-policy.md          # 什么算错误、什么算偏好、禁止清单
  hedge-strength.md               # 5 级强度表与守恒规则（核心）
  terminology-governance.md       # 术语抽取/冻结/双语/terms.json 格式
  register-guide.md               # 六种文体的语域速查
  translationese-catalog.md       # 中译英直译腔 20+ 模式
  output-contract.md              # result.json 字段、状态、别名
  case-intake.md                  # 未知 case.json/编码/LaTeX/PDF 适配
  quality-rubric.md               # 100 分自评表与基础 Agent 失败点
scripts/                          # 8 个脚本，仅标准库
  intake.py                       # 读 case、切分、受保护片段、术语候选
  seed_edits.py                   # 生成全量 no-change 骨架，只改有缺陷的行
  audit.py                        # 确定性守恒审计（blocking/warnings）
  review.py                       # 编辑质量复审：空泛理由、过度改写、风格漏改
  merge_edits.py                  # 合并分批 edits、查重查漏
  assemble.py                     # 机械拼装正文、填 contract、写交付
  selfcheck.py                    # 交付前一致性门
  polishlib.py                    # 共用库（切分、span、强度、词表）
assets/
  glossary-seed.json              # 44 个双语术语 + 17 条短语替换
  style-rules.json                # 18 条机器可读风格规则
examples/                         # 合成示例（明确标注，非正式案例）
  demo-case/                      # case、task、edits、示意 result
  minimal-call.md                 # 最小调用示例
  before-after.md                 # 原文→改文示意
tests/
  fixtures/                       # 3 组合成测试文本 + 好/坏变体
  run_tests.py                    # 53 项自检（含种子缺陷、边界用例）
  compare_conditions.py           # 模拟基线 vs Skill 的对照实验
  README.md
src/reproduce.py                  # 唯一入口：校验包结构 + 跑回归，PASS 才 exit 0
src/format_check.py               # 格式门：JSON/YAML/frontmatter/链接/包体积/编码
src/arm_validate.py               # 最小 JSON-Schema 校验器（对着内置官方 schema）
src/package_bundle.py             # 打包器：跑门 → 写 trace → 回填校验和 → 出 zip
schemas/                          # 内置三份官方 ARM schema，离线可复算
  arm-manifest-v1.json
  characterization-v1.json
  trace-step-v1.json
results/
  run.log                         # 上一次 src/reproduce.py 的输出
  format-check.json               # 格式门逐项结果（可复算）
  arm-validation.json             # schema 校验逐项结果
  skill_manifest.json             # 机器可读的文件清单与规模（跑出来的，非手写）
trace/trace.jsonl                 # 编写与验证过程的可追溯记录
skills/                           # 可安装副本（与根目录 Skill 同内容）
Dockerfile / requirements.txt     # 运行环境（仅标准库，无 GPU）
```

## 3. 依赖与快速自查

**依赖**：无第三方包。Python 3.8+ 标准库即可；润色由加载 Skill 的 LLM 执行，
脚本只做切分、审计、拼装、自检。

**一条命令自检**：

```bash
python3 src/reproduce.py
```

它检查必需文件与 SKILL.md frontmatter，跑 53 项回归，再跑格式门，刷新 `results/run.log`、
`results/format-check.json` 与 `results/skill_manifest.json`，全部通过才 exit 0。

格式门可以单独跑：

```bash
python3 src/format_check.py
```

覆盖 8 项：JSON 可解析、`resources.yaml` 结构、SKILL frontmatter、Markdown 相对链接可达、
安装包体积（≤50 文件 / 单文件 ≤500 KB / 总量 ≤2 MB / 无符号链接）、`arm_manifest` 引用路径存在、
`trace.jsonl` 逐行 JSON 与 `step_order` 递增、文本编码（无 BOM、无 NUL、UTF-8 可解）。

**出提交包**：

```bash
python3 src/package_bundle.py     # → dist/academic-language-polish-arm.zip
```

它串起全部质量门，然后按 ARM v1.1 协议生成提交物：写 `trace/trace.jsonl`（时间戳落在
`execution.ran_at ± wall_time_s` 内、tool_call 与 tool_result 成对、artifact 步骤指向包内真实文件）、
为每个 artifact 记 `checksum_sha256`、回填 `arm_manifest.json` 的 `execution` 块，最后打 zip。
zip 内时间戳**按 UTC 写入**——ZIP 本身不存时区，写本地时间会让每个产物相对 `ran_at` 偏移 UTC 时差，
在"mtime 必须落在运行窗口内"的准入检查里被判失败。

**完整调用**：

```bash
SKILL_DIR=/skills/weekly-skill   # 本目录安装位置
python3 "$SKILL_DIR/scripts/intake.py"  --case /input/case.json --task /input/task.md --work /app/work
# 按 references/terminology-governance.md 写 work/terms.json
# 按 SKILL.md 写 work/edits.jsonl（一句一行）
python3 "$SKILL_DIR/scripts/audit.py"    --work /app/work
python3 "$SKILL_DIR/scripts/review.py"   --work /app/work   # 建议：编辑质量复审
python3 "$SKILL_DIR/scripts/assemble.py" --work /app/work --output /app/output
python3 "$SKILL_DIR/scripts/selfcheck.py" --work /app/work --output /app/output
```

`selfcheck.py` 退出码 0 才交付。示例见 `examples/minimal-call.md`。

**输出**：`/app/output/result.json` 必含输入 `output_contract` 的全部字段 + `case_id`，并保留
状态、主结果（`polished_text`）、逐句证据（`edits[].original/revised/type/reason/source_span`）、
术语表、声明的强度变化、不确定性与审计摘要。另有人类可读的 `polished_text.md`、
`change-log.md`、`terminology.md`、`changes.diff`、`audit.json`。

## 4. 适用范围与已知限制

**适用**：已有学术文本的语言层润色、审校、术语统一、语域调整、中译英去直译腔。

**不适用**：
- 纯内容问答（"这段什么意思"）→ 直接回答，不改写；
- 以翻译为主的任务 → 先翻译再润色；
- 从零写作、补造数据/文献/结论；
- 图片内文字、扫描件版式（需先文本化）；
- 判断"科学上是否正确"——本 Skill 只保证语言层不改变作者主张。

**已知限制**（会写入 `uncertainties`）：
- 强度/因果/时态检测基于词表与正则，罕见表达（如 `attenuate`、`blunt`）可能漏检，需人工复核；
- 术语种子表为通用学科，细分领域需追加；
- 对诗歌、法律条款、专利权利要求等特殊文体，最小编辑策略可能偏保守；
- PDF 需先文本化，不处理扫描图像；
- 官方 3 个隐藏案例不可见；对照实验是模拟基线，不是模型实跑。

## 5. 维护信息

**测试**：

```bash
python3 tests/run_tests.py            # 53 项回归
python3 tests/compare_conditions.py   # 对照实验
```

覆盖：3 组合成文本成功交付、数字/引用/强度/术语/时态/公式/块修改被抓到、
声明式改动被接受、切分确定性、空输入诚实失败、ID/类型/术语边界/展示性动词等边界用例。

对照实验在 3 组合成文本上比较"最小编辑 Skill"与"模拟流畅改写基线"（明确标注为模拟基线，
非模型实跑）：Skill 0 blocking，基线分别 4/2/2 条守恒违规；结果写入 `tests/comparison.md`。

**维护规则**：
- 强度规则只改 `references/hedge-strength.md` 与 `scripts/polishlib.py` 的词表；
- 术语只追加 `assets/glossary-seed.json`；
- 风格 lint 只改 `assets/style-rules.json`；
- 每次改动后跑 `src/reproduce.py`，全绿再交付。

**版本**：
- 2.1.0：新增 `review.py` 编辑质量复审、模拟基线对照实验、ID/类型/术语边界容错、
  展示性动词与否定/量词同义处理、DOCX/PDF 输入。
- 2.0.0：术语表 + 守恒审计 + 机械拼装 + 自检门 + 合成回归测试。
- 1.x：单文件 Skill（仅提示词与规则，无确定性校验）。

**说明**：本包中的示例与测试文本均为**合成文本**，明确标注为示例/测试用途，
不是任何正式评测案例的答案，也不包含预生成的正式结果。
