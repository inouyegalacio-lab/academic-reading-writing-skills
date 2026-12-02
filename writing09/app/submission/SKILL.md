---
name: run-grounded-methods
description: Draft editable Methods and Experimental Setup sections from computational study records; reconcile configuration, run-time settings and evaluation evidence while identifying missing reproducibility details.
---

Read /input/case.json and task.md. Capture the original case_id, requested language, scope, audience, length, output_contract and file formats. Locate mounted records via environment/resources.yaml. Work under /app/work, preserving inputs. Save an early partial /app/output/result.json with every original contract field, then refine it. This workflow specializes in already documented computational experiments and quantitative data analysis.

1. Make a run inventory. Separate completed runs, intended protocols and code capabilities. Record filenames, versions/hashes if available, run IDs, experiment arms, dates and splits. Match logs to configs using run ID, commit or a recorded command; similar filenames alone are weak evidence. Build a dependency sequence for the actual pipeline: input artifact, transformation, output, decision/stopping rule and next consumer. Attach a real source location to each step. Use past tense for confirmed execution and conditional wording for plans.

2. Extract settings into a parameter matrix keyed by run, phase, object and parameter. Record exact value and unit, source file, JSON pointer or source lines, version and evidence class. Distinguish effective run-time values, requested configuration and code defaults. An intended epoch cap and the epoch at which training stopped are different parameters. Preprocessing fitted on training and applied to test must retain these distinct roles. Do not resolve apparent conflicts across different units or definitions until they have been reconciled with a documented conversion. Preserve original representations. Where a log omits a setting, report the configured value as configured only. Two conflicting effective records remain unresolved.

3. Use reconcile.py on JSON evidence. Input is a JSON array of rows with run, phase, object, name, unit and sources; each source contains file relative to source root, RFC 6901 pointer to a scalar, and kind (effective/configured/default). Include empty sources for missing items. Check identity/scope/unit semantically before assigning evidence classes. For plain logs, YAML, code or notebook cells, transcribe into a sidecar JSON preserving original file, line/cell/key, run, text and value, then verify against the original and retain this sidecar with the evidence map. Keep unsupported, corrupt or inaccessible files in the gaps log. Use python /skills/weekly-skill/reconcile.py SOURCE_ROOT plan.json facts.json. Standard library only. Unresolved source pointers quarantine that row as partial; malformed plan structure must be corrected before retry. A validated pointer confirms a value at a location, not the interpretation of that location.

4. Draft a coherent section using the resolved records. Cover six elements as applicable: ordered method steps; setup by arm and phase; a parameter table; dataset provenance/version, sample and split counts, grouping, randomization and preprocessing; controls, evaluation metrics, independent repeats and uncertainty; environment and limits. For controls compare split, compute budget, stopping rule, tuning and metrics on the same population. Distinguish folds, seeds and independent experimental units. Check mutually exclusive split counts against the stated denominator; distinguish percentages from counts, repeated folds and excluded samples. Preserve exact commands only when documented. Separate commands seen in logs from proposed rerun instructions. List applicable hardware, software, commit, data access, seed and entry point, or state precisely which are missing. Do not imply execution or reproducibility from a README alone.

5. For each methods sentence and parameter-table cell, record its source key or locator. Render numeric prose and table entries from the same reviewed facts. Recheck final text number by number for run, phase, object, unit, sign and precision. For conflict or missing rows do not insert a guessed value. Keep concrete author questions in a separate register with run, missing decision and consequence (e.g. which split controlled early stopping?). Report any config override with both source locations. Explain limits through the specific population, hardware or operating range left untested. Include a change record and source map with the final manuscript. If a paper contains relevant figures, verify caption, panel, conditions and axes against the actual supplied figure; do not derive parameters unavailable in the source.

6. Produce requested editable manuscript and artifacts in /app/output. Markdown is suitable when no format is specified. For Office deliverables render actual PDF/PNG previews and inspect headings, tables, citations and pagination. Verify the saved result.json, relative artifact paths and original output_contract fields. State success or partial status based on the deliverables and identify exact outstanding confirmations. Report local validation separately from official evaluation.

Minimal illustrative invocation: run python /skills/weekly-skill/example.py in a scratch directory; then python /skills/weekly-skill/reconcile.py . plan.json facts.json. In this synthetic example R1's training batch size resolves to 16 with status effective and disagreement true; its configuration requested 32. A separate test row resolves to 8. Do not reuse example values for actual cases.

## 输出契约

机器可读基础约定见同目录 result.schema.json（无需联网）。以下为 result.json 的字段与类型模板，不是案例结果。按 /input/case.json 的 output_contract 原样保留必填键、类型和枚举；如其要求顶层字段，将下面 result 内对应字段提到指定位置。case_id 从实际输入读取。没有未确定项或改动用空数组；不可读与未报告分开写。

```json
{
  "case_id": "<复制输入>",
  "status": "partial",
  "sources": [
    {
      "id": "S1",
      "file": "<实际相对路径>",
      "locator": "<段落/单元格/键/物理页>",
      "quote": "<逐字短引>"
    }
  ],
  "uncertainty": [
    {
      "location": "<待核位置>",
      "reason": "<原因>",
      "next_check": "<补证方式>"
    }
  ],
  "changes": [
    {
      "location": "<字段或段号>",
      "before": "<原值>",
      "after": "<新值>",
      "reason": "<依据>"
    }
  ],
  "artifacts": [],
  "result": {
    "steps": [],
    "parameters": [],
    "data_splits": [],
    "controls": [],
    "reproduction": [],
    "gaps": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真正把散落的实验材料整理成可执行的方法与实验章节，覆盖步骤、设置、参数、数据、对照与限制并交付可用成稿？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：步骤、参数取值、数据集版本与划分、训练与评测条件是否与配置文件、实验日志和代码一致，是否存在为段落顺畅而补出的数值？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖任务要求的六类要素：步骤、实验设置、参数、数据集、对照、复现与限制？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：每条参数与步骤能否追溯到具体材料，缺口与人工确认项是否可被复核？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同材料、模型与预算下，加载 Skill、插件或工作流后章节的齐全度、准确性与条件一致性是否提升？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少作者翻配置、追问实验细节和重写段落的时间与返工？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明章节质量改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成“从代码、配置、日志、数据说明抽取要素—对齐正文—发现缺口并追问”的能力，而不是填空式章节模板？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：要素抽取、参数对齐、条件校验、缺口追问等方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案的边界与价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 在给定材料下能否正确触发，用户能否按说明完成一次章节补写？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在更换论文方向、材料形态和重复运行时能否持续产出可用章节？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对材料缺失、配置冲突、参数无来源、数据集版本不明、权限不足等情况的识别与处置？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、依赖、配置、示例、适用边界、需人工确认项和维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、配置、要素清单模板、参数表模板、追问清单等资源能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的章节样例、题集、失败模式和实践经验？记录 是/否/材料不足，并附文件或位置。

## 限制与失败处理

标量 JSON 参数，单位在比较前人工对齐。不能推断未记录的有效值、版本或实验状态。 有效记录矛盾→conflict 且值为空；文件不存在→partial；键重复→先按阶段/对象区分再核对。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

从正文参数返回材料 file/pointer、run 和 phase；逐项检查 units、冲突和未解决项。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

reconcile.reconcile(root,rows) 按 run/phase/object/name 选取同作用域的生效/配置/默认值。统一整数与等值浮点比较；布尔和字符串不作数值。坏指针或文件缺失只将受影响参数置 partial，保留其他行；看 unresolved 中的具体文件、指针和异常。

本地对照基线：按 JSON 字面串比较；遇到首个坏键中断。测等值数值的分组数，以及损坏一阶段后另一阶段是否可核验。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 标量文件的来源指针

空指针读取整个 JSON 标量；斜杠指针读取对象中名称为空的字段。若路径指向对象或数组，保留无法作为标量证据的错误。
