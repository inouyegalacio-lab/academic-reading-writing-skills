---
name: cross-paper-evidence-graph
description: Build and query a directed scientific literature graph with independent source identities, JATS paragraph anchors, alias decisions and paper-scoped findings.
---

Read /input/case.json, task.md, output_contract and environment/resources.yaml. Preserve case_id and all required output fields. Save an early partial result under /app/output and work under /app/work. Follow the case's language and scope.

1. Establish the independent paper identities from corpus-manifest.json. Map each to its own DOI, authors, title, license, hash and material filename; use supplied hashes as supplied, report independent verification only if performed. Read primary-material.json and secondary-material.json and use material.json as an index. Different renderings of the same DOI are one paper. Root metadata describes the first paper. Build corpus.json directly from the real paragraph records: {source_id:{paragraph_id:exact_text}}. Preserve organizer JATS IDs, punctuation and source namespaces. Check duplicate paragraph IDs before forming the dictionary. Open secondary-publisher.xml to resolve flattened inline formulas where necessary. Mark absent figure pixels, supplementary measurements or unresolved typography as unavailable. Use native paragraph IDs in all citations.

2. Read the sections in each paper and build a mention inventory. For each significant entity record stable ID, label, type, aliases and evidence entries {source_id,paragraph_id,quote}. Types include concept, method, material, sample, dataset, model, task, metric, finding and person. Each short quote must occur in the cited paragraph and identify the object. Use separate IDs for paper-specific samples, model runs, datasets and findings. Capture core results and conditions, including negatives. Track requested but unreported items in gaps.

3. Compare candidate aliases across papers. Check definitions, identifiers, role, units, material composition and granularity before merging. Shared concepts get a common node with mentions from both papers. Preserve distinct instance nodes and link them to the concept only where supported. Record every consequential merge, rejected merge and unresolved ambiguity in alignment: id, nodes (canonical IDs), decision (shared_concept/distinct/unresolved), reason and evidence from both sources. A common acronym or normalized spelling only proposes a match. Keep stable IDs on updates; append mentions, log mappings and record changed or conflicting edges alongside their original scope.

4. Write graph.json with nodes, edges and alignment arrays. For each directed edge specify id, subject, relation, object, source_id, scope, basis, evidence. Use explicit verbs with documented direction: uses from study/method to resource; measures from instrument or procedure to metric; compares_with between specified comparators; outperforms from better to comparator under the named metric and conditions; supports from evidence-bearing finding to conclusion. Use additional verbs if required and define them. basis is direct, attributed or inferred; give rationale for non-direct links. Record hypothesis, polarity, comparator, group, unit and uncertainty as applicable. Verify the quoted verb and its arguments in context. Do not infer a scientific relationship from co-occurrence. Keep disagreement as separate claims with separate evidence. Distinguish a paper citing an earlier result from a paper measuring it.

5. Write queries.json as an array of at least three questions chosen using actual graph IDs. Include (a) an outgoing or incoming relationship for a named entity, (b) a source-scoped finding or method query for the other paper, (c) a cross-paper alignment/ambiguity question. Edge filters use exact AND matching: {"mode":"edges","where":{"source_id":"S2","relation":"uses"},"question":"Which resources does S2 report using?"}. Alignment queries use {"mode":"alignment","decision":"distinct","question":"Which candidate aliases denote distinct objects?"}. Execute python /skills/weekly-skill/query.py corpus.json graph.json queries.json answers.json. The Python 3.8+ standard-library tool checks evidence, source scope, IDs and endpoints before returning result subgraphs and supporting quotes. A no_supported_match answer means no verified edge satisfying the filters in this inventory. Inspect actual answers; choose questions meaningful to the corpus and explain in natural language. Retain uncertainty even for empty results.

6. Verify every endpoint, quote, unit and cross-paper decision against the original paragraph, including whether the evidence supports the relation direction. Literal checking cannot decide scientific entailment. Check coverage separately for both sources and ensure that none of the first paper's metadata migrated to the second. Deliver graph, corpus/locator index, actual queries and answers as machine-readable files in /app/output; integrate them as required by the original result.json contract. Include status, limitations, source metadata and change log. For inaccessible sources deliver verified partial subgraphs and list blocked locations. Do not claim benchmark gains without platform measurements.

Minimal runnable example: run python /skills/weekly-skill/example.py from a scratch directory. It generates a small synthetic corpus, graph and three query files/results using the same function as the CLI. Illustrative questions retrieve two paper-specific sensor instances and their rejected merge. Replace example inputs with actual source records for every formal case. No package installation needed.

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
    "nodes": [],
    "edges": [],
    "alignment": [],
    "queries": [],
    "answers": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真正把一批论文转成带证据的节点与边，并按任务要求交付可查询的图谱？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：实体是否真实出现在论文中、关系类型与方向是否与原文一致、实体合并是否正确？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖任务要求的实体类型、关系类型、证据字段与查询问题？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：节点与边能否回到论文的具体位置和原文片段，合并与冲突处置是否有记录？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同文献与要求下，相比不加载 Skill 的基础 Agent，图谱质量是否提升？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少逐篇摘录、人工比对、重复合并与查询返工？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过同输入对照证明改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有方案不具备的跨篇对齐、证据绑定或增量更新能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：实体规范化、关系约束、证据定位或冲突处理方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案的边界和价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 能否正确触发，用户能否按说明对一批论文完成一次构建与查询？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同主题、不同文献质量和重复运行下能否持续产出可用图谱？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对文献缺失、PDF 无法解析、实体同名、关系证据冲突、查询无结果等情况的识别与处置？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：实体与关系类型定义、依赖、示例、适用范围和维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、schema、题集、参考图谱和查询模板能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的案例、图谱样例、标注经验和真实应用价值？记录 是/否/材料不足，并附文件或位置。
- [ ] GitHub 加分：是否有可匿名验证、直达本作品的真实地址？缺少则留空。

## 限制与失败处理

每篇使用自己的 JATS 段号；实例跨篇区分。抽取器仅覆盖明确命名的英语论元和有限动词。 无标识/同义证据不足→unresolved；只有共现→零条边；无查询结果保留检索条件。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

每个节点/边按独立 source_id+paragraph_id 回查 quote；至少三条查询保留返回子图。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

rules.align(a,b) 用类型、标识符或相同定义作跨篇对齐；rules.extract_edges(source,para,text,entities) 只从显式英文 uses/measures 及过去式产生有向候选。提交前检查否定、从句和引用归属，人工接受的候选再交 query.run 做端点、来源和查询校验。

本地对照基线：按同名合并、同段共现连边。比较是否保留不同样品及是否产生无依据边。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 候选边的论文归属

候选关系仅使用归属当前论文的实体；未标来源的实体按调用者提供的当前篇清单处理。跨篇复用同名实体前需补来源。
