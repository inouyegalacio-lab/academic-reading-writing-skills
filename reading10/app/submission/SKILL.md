---
name: section-linked-paper-notes
description: Build searchable scientific paper notes in original section order with fielded claims, exact evidence anchors, conditions, limitations and a reusable paper card. Use for structured reading notes, paper summaries, or evidence lookup.
---

Start with /input/case.json and task.md. Read case_id, every original output_contract field, requested scope, language and artifact types. Locate actual sources and identify each by filename and version. Work under /app/work. Save early partial results under /app/output/result.json and update as sections are verified.

1. Establish the paper outline from the actual headings and reading order. Record section path, page span, objective and relationship to the preceding section. Preserve nested headings, appendices and unnumbered conclusions. For a letter with no headings use labeled paragraph ranges; mark editorial labels explicitly. For reviews keep evidence attributed to the cited study; for theory papers record assumptions and validity domains instead of inventing datasets.
2. Obtain one UTF-8 source text per document, preserving physical page breaks (form feed) and blank paragraph boundaries. Use pinned tools from environment/resources.yaml. For PDF start with pdftotext -enc UTF-8 input.pdf source.txt. Check first/last paragraphs, column transitions and captions against rendered pages. For scans OCR only accessible pages and visually check quoted text; for encrypted/incomplete sources record exact unavailable scope. For tables verify row, column, header, denominator and unit against the original. For figure-only evidence use panel/axis and visually confirmed caption or label. Never imply exact measurements from an unlabeled plot. Keep supplied texts immutable; if correcting OCR, retain original, corrected excerpt and reason. Use genuine native section/paragraph anchors for nonpaged sources; treat the helper's p1 as an extraction segment rather than a printed page.
3. Run python /skills/weekly-skill/anchors.py source.txt > blocks.json (Python 3.8+, standard library, offline). Each pN.bM identifies a physical page and a text block within this source. Freeze this text version for all later runs. Assign sections to ranges, checking boundaries where two sections share a page. Work one section at a time. Read cited Results and Methods together before interpreting abstract claims.
4. Write atomic notes: id, section_path, role (question/data/method/finding/conclusion/limitation), claim, conditions, evidence, tags, aliases, attribution and epistemic_status. Each evidence item has source filename, anchor, short exact quote and where available section, table cell or figure panel. Capture a reported quantity with variable, unit, comparator, population, uncertainty and experimental condition where given. Record negative findings and caveats next to the relevant finding. Separate explicit author limitations from reader inference and identify the grounding observation for each inference. For conflicts keep both readings and anchors. For unreported fields specify the searched sections in a separate gaps list. Mark unknowns explicitly.
5. Assemble notes into the original outline. For each section give its question, what it contributes and how the next section uses it. Build the reusable paper card by referencing note IDs for question, data, method, findings, conclusion and limitations. Build a tag/alias index of canonical concepts to note IDs; merge synonyms only when variable, units, scope and meaning agree. Preserve conflicting results as separate entries. For long papers checkpoint completed ranges and pending ranges so the next pass resumes without duplicate notes.
6. For each document group the evidence-bearing notes with only that document's evidence into notes.json (JSON array). Run python /skills/weekly-skill/anchors.py source.txt --notes notes.json. An empty list and exit 0 confirm literal anchor checks. Review every flagged ID. For purely visual evidence inspect the panel directly, record its position and the verified observation separately. Independently reread each quoted passage: confirm it supports the claim's direction, strength, conditions and attribution. Quote matching alone cannot establish this. Compare the outline with the original contents, all requested fields with the card, and all tag and card references with note IDs. Record meaningful corrections with affected ID and reason.
7. Write all original contract fields including case_id, status, evidence and uncertainty in result.json. Deliver card, outline and index in the requested format and language; retain machine-readable note IDs and links. Render previews of requested Office artifacts. On partial completion identify missing source/sections, reason and next check. Keep local validation distinct from platform comparisons.

Illustrative call: source.txt contains “Only coated samples were measured.” and notes.json contains [{"id":"N1","claim":"Measurements covered coated samples only.","evidence":[{"anchor":"p1.b1","quote":"Only coated samples were measured."}]}]. Run the check in step 6; illustrative output is []. With two sources, p1.b1 always resolves within its own filename.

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
    "outline": [],
    "notes": [],
    "card": [],
    "index": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真的把一篇真实论文变成与章节对应、字段齐备、可继续使用的笔记，而不是一段压缩后的通读摘要？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：笔记中的论断、数值、变量与方法条件是否与原文一致，锚点是否指向真正对应的位置？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖论文的关键章节与要素，包括研究问题、数据、方法、结果、结论、限制？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：每条关键笔记能否按锚点回到原文，章节切分与抽取过程能否被独立复核？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同论文、相同解析方式和相同条件下加载成果后，笔记的结构性与可靠性是否优于基础 Agent？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少单篇论文的整理耗时、人工补写、返工与重试？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否用同论文集合、同解析方式、同预算的公平对照证明改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基线不具备或难以稳定实现的章节对齐、字段化、锚点回链与可检索笔记能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：章节切分、字段抽取、知识点归并与锚点校验的方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有摘要方案或笔记模板的边界与价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 是否能正确触发，用户是否能按说明完成一次“给论文、出笔记”？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同论文类型、篇幅和重复运行下能否持续产出可用笔记？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对扫描件、加密或权限受限文档、双栏错序、图表公式缺失、超长文、非中文论文等情况的识别与处置？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、字段字典、锚点格式、依赖、示例、适用范围与维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、字段模板、题集、解析配置与示例笔记能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的论文案例、笔记模板、Benchmark 与真实使用经验？记录 是/否/材料不足，并附文件或位置。
- [ ] GitHub 加分：是否有可匿名验证、直达本作品的真实地址？缺少则留空。

## 限制与失败处理

纯文本 form-feed 分页，或传入横排 2–3 栏坐标行；自测为双栏和新增封面，要求同一来源版本链。 引文多处出现→ambiguous；正文变化→missing；无原版则只报告新位置候选。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

笔记 ID→source_id→新旧块地址→逐字引文；统计无证据与歧义项。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

relocate.ordered_blocks([{width,rows}]) 处理每页坐标行；relocate.relocate(old,quote,new_blocks) 仅当同一文档新版本有唯一命中时给出新地址；保留原 anchor 和 candidates；对更新后的块重跑 anchors.verify。

本地对照基线：逐行阅读和固定页码。比较顺序正确行数及插入封面后的定位恢复。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

核验笔记和跨页重定位使用同一引文匹配规则。含数值的引文要保留数字、正负号、小数点及单位上下文。若不同页出现同一句，查看所有候选后再确认。改变实验条件或否定词也可能改变含义，核对时应阅读引文所在的完整句子。

## 笔记标识核验

核验器逐条报告缺失、空白和非文本标识，同时继续检查同批其他笔记。
