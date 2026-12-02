---
name: aligned-literature-translation
description: Translate scientific documents into source-aligned bilingual segments, with a case-specific terminology ledger, literal checks and a semantic review. Use for whole papers, selected sections, continuation or translation audits.
---

Read /input/case.json and task.md. Record the exact case_id, original output_contract, translation direction, requested sections, artifact types and preferred terminology. Locate and open each source. Work in /app/work and publish result.json and requested artifacts in /app/output. Use the task language. Save partial progress before long passes.

1. Inventory before translating. For PDFs use pdftotext -layout and compare a page render with its text. Read columns top-to-bottom within each band delimited by spanning headings. Inspect the end and start of adjoining pages before joining lines. Keep every contributing page/column in the locator. For scans use available OCR and verify the crop; mark unreadable glyphs with their location. Distinguish running headers from repeated scientific content. For XML, Word or Markdown use native section/paragraph identifiers. Use an immutable ordered source array of {id,locator,text,protect}; assign one ID per paragraph, caption, heading, table cell or footnote in scope. Include sentence indices for multi-sentence claims. Check inventory against page starts/ends, figures, tables and appendices before using it as the coverage denominator.

2. Build terms from the source and supplied glossary. Store source, target, sense and first defining location. Prefer the supplied terminology, then explicit definitions, then domain usage. Store an ids list for a restricted sense. Preserve symbols and identifiers exactly. Keep first-use expansions, abbreviations and case. Mark exact formula strings, equation labels, unusual units, author-year citations and dataset IDs in protect. In prose localize Figure/Table labels but preserve their number and referent.

3. Translate a section at a time. Read the preceding paragraph and next heading for context; emit only the assigned IDs. Maintain one target entry {id,text} per source entry. Carry forward abbreviation meanings, term choices and unresolved pronouns. Translate each scientific proposition, retaining which treatment acts on which outcome, baseline, comparator, exceptions, negation scope, modality and uncertainty. Preserve caption panel letters, axis variables, table units and equation numbering. For example, “did not significantly increase” means “未显著升高”; “显著降低” would reverse the claim. Resolve “it” to a named object only when the source supports that choice. Record plausible alternatives when it does not.

4. Save the combined ledger as UTF-8 JSON with keys source, translation and terms. Run python /skills/weekly-skill/audit.py /app/work/ledger.json. Python 3.8+ standard library; no installation or service needed. Exit 1 with a JSON list means review findings. A minimal illustrative input is {"source":[{"id":"p2.s1","locator":"PDF p2, left, paragraph 1","text":"The offset was 3 mV [2]."}],"translation":[{"id":"p2.s1","text":"偏移量为 3 mV [2]。"}],"terms":[{"source":"offset","target":"偏移量"}]}. Expected output is []. Unit checks cover common literal units; protect additional units case by case. A glossary hit does not establish sense correctness. Formatting differences can trigger review. Record the evidence for an accepted equivalent.

5. Review each aligned sentence even when the audit passes. Pair each quantity with its unit, variable and group; swapped values can leave counts unchanged. Underline the scope of each only/not/unless and map its scope in the translation. Check causal direction, concessive clauses, comparisons and antecedents. For a changed glossary entry revisit earlier affected IDs. Log ID, before, after and reason. Re-run checks. Mark incomplete sections and ambiguous readings with source locations; distinguish absent material from OCR failure and unresolved terminology.

6. Emit every original contract field with case_id, bilingual content, locators, terms, status, uncertainty and revision records in the requested structure. Retain ledger separately if needed. Include a short basis for consequential term/relationship choices. Produce readable previews for any requested Office artifact. Reload result.json, verify coverage/order and inspect artifact paths. On deadline preserve verified segments and list outstanding IDs. Actual use gains are measured by the platform.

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
    "aligned_sentences": [],
    "terms": [],
    "review": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真的把一篇（或一个明确段落区间）的真实文献翻译成可用的双语对照结果，而不是只给大意或改写？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：术语、指代关系、否定与限定、数字单位、公式与文献编号是否与原文一致，而不是看译文是否通顺？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖任务要求的要素：全文段落、图表题注与表头、公式与编号、文献引用标记、术语表条目？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：每一段译文能否指回原文的具体段落与句子，并说明译法依据？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：同篇文献、同同术语表口径下，加载 Skill 后相比基础 Agent 在术语一致率、长文完整率和事实准确率上的提升？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少分段整理、查术语、对照排版与逐段校对的时间？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否用公平对照证明“更准、更全、更省时”？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 不具备的能力，例如术语表强制约束与全篇回填、跨页段落接续与上下文携带、段落级对齐输出、公式与引用标记保护、译文自检清单？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：分段策略、术语抽取与锁定、上下文携带、数字公式回填、译文自检规则是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明新增能力相对已有翻译方案的价值边界？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 能否正确触发，用户能否按说明完成一次从原文到双语对照的完整翻译？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同长度、排版与重复运行下能否稳定产出完整译文？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：遇到文字层缺失、扫描件模糊、公式与表格为图片、参考文献无法解析、原文残缺或语言混杂时的处置能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、依赖、输入要求、术语表格式、段号与对齐约定、未译标注规则、限制与维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、术语表、分段规则、题集与评分表能否被别人直接用于新学科文献？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的翻译案例、术语资源、核验口径和实践经验？记录 是/否/材料不足，并附文件或位置。
- [ ] GitHub 加分：是否有可匿名验证、直达本作品的真实地址？缺少则留空。

## 限制与失败处理

已测英文原句、简体中文译文、两句一个段落；按段输入，无 PDF 页数假设。缩略语规则有限，等句数也可能错位。 一句拆为多句→保留原段、人工填写映射；术语多义→分 sense 和适用 ID，不自动采纳译法。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

用页、段、区间切回原句并逐条核对限定词；同义改写需解释。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

sentences.align([{page,paragraph,source,target}]) 先按段落切句，输出句 ID、原文字符区间和逐句译文候选；数量不等时保留整段并置 review。sentences.glossary(rows,preferred) 按作者给定词表、全词命中、首次出现和后续 ID 生成术语记录，再用 audit.audit 对作用域内译名复查。

本地对照基线：段号作唯一证据键；zip 截短不等长句表。比较可区分条目数和进入错位审查的条目数。 使用同一自建输入、预先指定的期望值；在完整开发工程的根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

审校退出码：audit.py 返回 1 并输出 JSON 数组表示发现待复核项。读取每项定位、处理或记录等价性后继续，不要把它当成未运行；无法读取台账应检查文件和字段。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

句级清单的 span 与 target_span 均为原段落中的字符区间，起点包含、终点不含。跨页重复段名使用页号区分；两侧句数不一致时保留整段译文供复核。audit.py 同时核查已识别单位与紧邻数值的配对，允许完整配对换序。相同单位的两个数被分配给错误实验组仍需按句意核查。

## 英文引号与双语定位

句号紧跟英文或弯引号且下一句以大写字母开头时，结束引号归入前句。缩写和复杂嵌套引号仍需逐句核对。
