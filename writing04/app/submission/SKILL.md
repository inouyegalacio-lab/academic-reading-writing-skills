---
name: traceable-citation-editor
description: Reconcile scholarly manuscript citations with a supplied reference library, verify claim-level support, record duplicate decisions and synchronize editing outputs after changes of order.
---

Read /input/case.json, task.md, the original output_contract and all actual manuscript, library and style files. Record case_id, target style/version, language and requested outputs. Use /app/work for intermediates; save partial /app/output/result.json early with real status and outstanding sections. Final editable artifacts belong in /app/output.

1. Freeze snapshots and inventories: record input filenames and hashes, manuscript section order, old reference labels and each citation occurrence in body, tables, captions, notes and appendices. Distinguish references from equation numbers, numerical ranges, footnote numbers and figure callouts. Assign stable record IDs independent of printed numbers and unique occurrence IDs per location. For DOCX inspect runs, hyperlink/field structures and superscripts; preserve original files, geometry, tracked changes and unrelated formatting when editing a copy. Protect reference-manager fields or use its supported export/update route.

2. Normalize the library into a lossless table. Retain raw source record and original fields. For BibTeX preserve author groups and protected capitalization; for RIS distinguish AU, PY, TI/T1, JO/JF, VL/IS, SP/EP, DO and TY. EndNote/CNKI imports may mix journal titles, year and online-first dates. Map to authors in order, title, venue, type, dates, volume, issue, pages/article number, DOI and URL. For DOI comparisons strip resolver/prefix, trim surrounding citation punctuation only when justified, and compare case-insensitively; retain original DOI spelling. Verify identifiers against actual source title/authors and appropriate version. Prefer publisher or repository record and compare with registered metadata when permitted. Log source, date and fields checked, including disagreements. Mark unresolved identifiers or missing fields explicitly. An inaccessible record or failed lookup alone does not establish fabrication.

3. Review duplicates before numbering. Equal DOI plus compatible title and authors supports a merge. Conflicting metadata under one DOI requires inspection. With no DOI compare title variants, author order, dates, venue, page ranges and explicit cross-language titles. Shared titles/authors or similar translations alone are insufficient. Record preprint, conference and journal versions as linked, retaining separate IDs where the cited result differs. Log every accepted/rejected candidate, reasoning, preferred fields and both old IDs. Preserve unresolved records for review.

4. For each factual clause identify exactly what requires citation. Store location and original clause, candidate source, inspected passage/section/table and short quote, decision (supported, partial, conflicting, unavailable), and rationale including population, comparator and direction. Place a verified citation beside the clause it supports according to target punctuation. Split a sentence's citation groups if sources support different claims. Use full text for a quantitative claim; flag gaps rather than attaching a topical source. Preserve author wording unless the task allows revisions. Record unchanged and removed citations as well as insertions.

5. For order-of-appearance styles, create a working traversal of the manuscript with {{cite:unique-id}} at reviewed occurrence positions, representing all containers in actual reading order. Build plan.json as in example.json. references have stable id and formatted text in the target style. merges maps duplicate IDs directly to a canonical ID with reason. clusters map each unique occurrence ID to locator and refs. Run python /skills/weekly-skill/citations.py draft.txt plan.json synced.json. Python 3.8+ standard library, no network or installation. Re-run from stable IDs after every reorder/deletion; update clusters for removed occurrences. Output includes body, ordered references, mapping, unused entries and merges. Convert logical bracket numbers to requested superscripts, range compression and punctuation at the actual manuscript ranges. Keep Zotero/EndNote field codes live when possible. For author-year style, use the requested CSL style or case example, group same-author/year entries and verify disambiguation suffixes in body and list. For footnotes apply the specified repeated-note rule. The default is numeric; APA7 renders parenthetical author-year labels for supported journal records.

6. Reformat each surviving record from verified fields. Follow provided style example for multilingual author names, item-type tags, abbreviated journals, edition, pages vs article ID, sorting, DOI and online dates. Retain unknown fields in the review ledger. Export the requested editable manuscript and bibliography/library format, plus a mapping from old markers to canonical records, field changes, unresolved items and sentence-level evidence. Inspect the final saved artifact independently: tally every in-text label against the bibliography and first-use order, check repeated clusters and captions, check every cited item has a unique entry, explain uncited entries per scope. Inspect the edit diff for collateral changes. Render requested Office files to PDF/PNG and check superscripts, line breaks and field display. On unsupported formats or missing sources deliver verified partial work and identify recoverable locations. Reload result.json and confirm all original contract fields, case_id, status, source links, changes and relative paths.

Minimal illustrative invocation: draft.txt contains "First {{cite:x}}. Second {{cite:y}}." Use bundled example.json as plan. Expected body: "First [1]. Second [1, 2]." These are synthetic records for illustrating numbering. Use case-specific records in formal runs.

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
    "body": [],
    "references": [],
    "mapping": [],
    "merges": [],
    "uncited": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否从一份真实稿件和一份真实文献库出发，完成引用插入、编号更新、文献去重、格式转换与来源核验，并交付可继续编辑的稿件和同步的文献表？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：每条引用是否落到真实、可定位的文献记录上，元数据是否准确，正文论断与所引文献是否真的匹配？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖任务要求的六类动作以及全部章节、全部引用点与全部文献条目？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：能否从成品回溯到原始稿件、文献库快照、每条引用的匹配依据和每一步改动？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：在相同稿件、相同文献库、相同目标规范下，加载 Skill、插件或工作流后，相比不加载的基础 Agent 是否提升引用管理质量？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：完成同等引用整理所需的人工修改量、逐条核对量、返工轮次和综合资源成本是否下降？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明质量或效率改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有文献管理工具不具备、或难以稳定实现的能力，例如编号连锁更新、正文与列表双向同步、论断级引用匹配、去重决策可解释？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：条目匹配策略、去重判据、编号重排算法、格式映射规则是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案（基础 Agent、通用文献管理工具）的边界和价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 是否能正确触发和调用，用户是否能按说明完成一次从稿件到成品的引用整理？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同篇幅、不同文献库来源和重复运行下能否持续产出编号一致、条目完整的成品？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对文献库字段缺失、DOI 解析失败、条目歧义、编号冲突、稿件格式不支持、文件损坏等情况的识别与处置能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、依赖、配置、示例、支持的目标规范、适用范围、限制和维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、去重规则、格式映射表、测试题集等资源能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的案例、失败模式和实践经验？记录 是/否/材料不足，并附文件或位置。

## 限制与失败处理

常规期刊条目、纯文本书目；APA 斜体、复杂姓名、书籍和特例应由目标 CSL/人工处理。 元数据不齐→列缺失字段；同名不同 DOI→保留候选；图注或交叉引用遗漏→以 occurrence ID 对账。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

正文标记→出现位置→稳定文献 ID→作者/年份/题名；检查一次调序和一次删除。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

无 formatted 的条目可指定 plan.style=APA7 或 GB/T7714-2015；styles.format_article(record,style) 输入 authors[{family,given}]、year/title/journal/volume/issue/pages 及可选 doi。compile_doc 从唯一引文占位符按首次出现顺序生成编号。APA7 支持常规括号著者年份及同名消歧提示；同年后缀须经核实后填写 year_suffix。

本地对照基线：只保留标题的引用条目。比较两种期刊条目在已知输入下与人工列出的期望字符串是否一致。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 连字符作者名

APA 期刊条目保留给定名中的连字符，例如 Min-Jae Hye Lee 写作 Lee, M.-J. H.。姓名字段须由调用者区分姓与名。
