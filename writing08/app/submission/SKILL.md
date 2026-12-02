---
name: evidence-led-introduction
description: Draft or revise a scientific introduction and related work from manuscript materials. Group prior approaches on comparable axes, derive bounded gaps and match contributions to the author's methods and results.
---

Read /input/case.json and task.md. Record exact case_id, output_contract, requested language, audience, word count, journal/style, sections and artifact types. Inventory actual supplied papers, bibliography, own methods, figures and results separately. Work in /app/work, write partial progress early, and place final files in /app/output. On a revision preserve supported wording and existing citation keys where possible.

1. Freeze a passage index from the original materials before writing. Each source has a stable ID, kind (prior/own), title, authors in order, year, publication/version, identifier if reported, and passages keyed by an actual section, paragraph, figure panel or table row. Verify provenance from paper or library records. Trace numerical claims to primary results including units, population, baseline and uncertainty. A title or DOI alone establishes neither a result nor a limitation. Mark conflicting versions and uncertain fields. Separate primary evidence from review authors' summaries; do not cite inaccessible originals as inspected.

2. Make a comparison matrix, one row per representative work: research question, method family, setting, data, evaluation axis, evidence and limits. Group by a dimension that explains a real design choice. Pick a common axis within each group and identify where comparisons break down. If studies use different datasets, measures or operating conditions, report those differences instead of ranking reported numbers. Log selection rationale, including scope of the literature pool and whether recent/representative coverage can be established from it. Avoid claiming exhaustive coverage from a supplied subset.

3. Draft the opening around a concrete decision or measurement and the operating constraint that makes it difficult. Move from that constraint to prior solutions. For each related-work paragraph, lead with the common problem or tradeoff, compare supported differences and give each claim its own citation. A group citation is appropriate only when every listed source supports the shared claim. Include a short bridge to the next paragraph. Avoid one paragraph per paper. Follow the requested language and citation style; preserve numbers and notation across translations.

4. Derive a gap from a traceable chain: papers compared, what they did establish, the particular condition/outcome left open, why it matters here, and which feature of this study addresses it. Distinguish explicit author limitations, omissions observed in supplied methods, and your synthesis. Challenge the gap against the strongest counterexample in the supplied works. Narrow or remove it if contradicted. “Not reported in these studies” cannot establish a field-wide absence. If available evidence supports no gap, record the unresolved question and restrict the prose accordingly.

5. Build a contribution map: sentence, claimed action/result, own source locator, relevant figure/table or method, provenance, comparator and scope. Proposing a method, implementing it and demonstrating an improvement are distinct accomplishments. Claim improvement only for matched baselines and measured conditions. For protocols or proposals use future tense for planned tests. Verify every cited panel label, denominator, unit and direction against the material. Do not generate surrogate figures or missing experiments.

6. Write a continuous editable manuscript with introduction and related work in the requested arrangement. Use the case's bibliography and format, placing citations directly beside the clauses they support. Keep tables used for reasoning in the evidence appendix unless requested in the main draft. Include reference metadata, claim ledger, scope limitations and a concise log of changed claims. For Word output generate a real editable DOCX and render a PDF/PNG preview; inspect references and paragraph breaks. If format unspecified use editable Markdown.

7. Check the final draft against the evidence map. For every externally supported assertion record a unique verbatim draft span including its attached citation, role and evidence entries. For every contribution map own work. Run python /skills/weekly-skill/audit.py draft.md ledger.json (Python 3.8+ standard library, no installation). The audit checks literal locations and citation strings; inspect each claim for semantic entailment, direction and completeness separately. The four-role check assumes a full introduction assignment; for a narrower request record omitted roles as out of scope. For a grouped citation, record the displayed marker and independently match each cited source to its bibliography entry. Compare each sentence of the final draft back to the ledger to detect omitted claims. Reopen result.json and all relative artifact paths; retain every original contract field, case_id, status, evidence, uncertainties and changes. Report missing or unreadable material separately and preserve verified partial prose.

Minimal illustrative invocation: run python /skills/weekly-skill/example.py in an empty work directory, then python /skills/weekly-skill/audit.py draft.md ledger.json. Expected output is []. The example uses invented paper fragments solely to demonstrate the interface. Keep quotations short and scoped to the original passage.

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
    "draft": [],
    "claims": [],
    "comparison_matrix": [],
    "gaps": [],
    "contributions": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否交付了可以直接进入论文的引言与相关工作，四个部分（研究背景、相关工作、研究空白、贡献）齐全并且彼此承接，引用落在具体论断上？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：关于他人工作的转述是否与原文一致、引用元数据是否真实、研究空白是否由已引文献的缺口推出、贡献表述是否与实际结果相符？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：背景、相关工作、研究空白、贡献、引用覆盖五个要素是否齐全，以及主要方法路线、关键工作和必要字段（作者、年份、来源）是否都有覆盖？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：每条引用能否回到来源，相关工作分组依据、空白推导过程和贡献对照关系能否被独立复核？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同论文材料、相同工具权限下，加载 Skill、插件或工作流后，成稿在论断准确、分组合理、空白成立、引用覆盖上的表现是否优于不加载的基础 Agent？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少从拿到材料到成稿的耗时、逐条核对引用的条数、改写轮次和综合资源成本？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明质量或效率改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有方案不具备、或难以稳定实现的写作能力，例如引用与论断绑定、按路线分组比较、空白推导、贡献与图表对齐？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：文献筛选、分组归纳、引用核验、写作与核对分离等方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案（通用对话模型、文献管理工具的综述草稿功能等）的边界和价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 能否在“写引言”“整理相关工作”“补引用”“核对贡献”等真实指令下正确触发，作者能否按说明完成一次可用的起草与核对？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同学科、不同篇幅论文、不同引用格式和重复运行下能否持续产出可用稿件？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对材料不足、文献库为空、引用查不到原文、目标期刊格式未知、语言切换、空白缺乏依据等情况下的识别与处置能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、依赖、配置、示例、适用学科与语言范围、支持的引用格式、限制与维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、证据表与分组模板、核对清单、题集能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的写作案例、Benchmark、分组方法与失败分析，以及真实应用价值？记录 是/否/材料不足，并附文件或位置。

## 限制与失败处理

纯文本或 Markdown，支持中英文 Unicode 区间；唯一逐字 span，重复句需加上下文。 未映射句或新加分句→列字符区间；图表证据缺失→降低贡献范围或保留问题。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

双向检查：引文回到来源，全文反向扫描回台账。即使覆盖完整仍要核对推论强度。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

audit.audit(draft,data) 同时检查 quote、locator、引文和成稿覆盖。coverage_map.uncovered(draft,data) 返回未覆盖原文区间；纯标题/过渡/参考文献可在 exclusions 中给 kind、唯一 span 和 reason，禁止借排除隐藏实质论断。

本地对照基线：仅检查已登记句能否在稿中找到。分别在结尾添加未登记英文句和中文分句，测漏检。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 缺失主张定位

未映射文本返回字符起止位置，使用 draft[start:end] 可还原同一片段。起点包含，终点不含。
