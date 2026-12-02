---
name: evidence-nanopublications
description: Split paper findings into scoped atomic assertions, bind them to exact source passages, and export local RDF nanopublications for review or reuse.
---

Read /input/case.json, task.md, original output_contract and actual materials. Use /app/work for intermediate files. Write early partial /app/output/result.json retaining case_id and every original contract field. Follow requested scope, language and artifact names. A nanopublication here is a local RDF dataset; four named graphs record its head, assertion, assertion provenance and publication information. Source authors and the current record creator have different roles.

1. Freeze a source inventory from each actual file: filename or supplied identifier, hash if available, title, authors, year, version, DOI, data source and gaps. Check front matter and supplement labels. Use null for unreported metadata and list where you searched. Never invent identifiers. Extract original passages verbatim with stable physical page, section and paragraph or figure panel/table cell anchors. For PDF verify extraction order against a render; for scans verify OCR with the image. Store a dictionary of locations and passage strings from the source before drafting claims. For a table anchor preserve headers, units, row and cell transcription. For a graphical trend cite a panel, caption and checked observation. Keep unreadable regions pending. Record source conflicts separately with both anchors.

2. For each in-scope conclusion ask which subject, relation, object, population, measurement condition, time and comparator would make it true or false. Split when one outcome can change while another stays true. Keep the necessary qualifiers, negation, uncertainty, sign, units and comparator with each resulting statement. Do not turn “not statistically significant” into equivalence. Map relation to measures, compares, associatedWith, predicts, proposes, reports or causes. Use causes only for a supported causal interpretation; attribute speculation to the authors. Distinguish the current paper's experiments from cited work. Use a qualified statement for negatives; consumers must interpret statement and scope jointly with subject/relation/object. The exporter models a claim node to prevent an unconditional edge.

3. Bind each candidate to the shortest passage or combination of passages that establishes all parts. Ask whether removing an excerpt would lose the comparator, condition or outcome; remove redundant excerpts. Direct means the source explicitly asserts or shows the result. Inference requires explicit premises and an explanation of the extra reasoning. Check swapped groups, reversed arrows, captions for the wrong panel, abstract overstatement, numeric rounding and competing versions. Withhold unsupported assertions in a pending list with reason and next check. Deduplicate only if source version, condition, polarity, subject, relation and object agree. Preserve multiple supporting passages and keep conflicts visible. Assign stable claim IDs scoped by case, source and version.

4. Write records.json in UTF-8 using the schema in example.json. sources keys identify source versions; passages keys are inspectable locators. claims contain a self-contained statement, scope, structured arguments, evidence list, basis and confidence reason. Add data-source metadata, conditional evidence dependencies or explicit uncertainty fields in JSON as needed. creator names the actual software or curator making the record. Use python /skills/weekly-skill/export.py records.json /app/output/claims.nq (Python 3.8+ standard library). No network or installation required. Copy records.json to output for human review. Running on bundled example.json gives one illustrative nanopublication with four named graphs. The example is synthetic.

5. Exporter checks controlled relations, nonblank literals, claim identifiers and exact quote containment at each cited location. Fix validation failures by revisiting the original. Where installed, load claims.nq with rdflib.Dataset().parse(path,format="nquads") and check that each head links to exactly one existing assertion, provenance and publication-info graph. Read each evidence set in context to judge scientific support; persistence of the quote alone cannot establish it. Run from a fresh work path to avoid stale outputs. For no supported claims report partial/undetermined with cause and pending locations. Map records into all requested result.json fields, retain status, evidence, uncertainty, change log and relative paths. Report official evaluation only when supplied by the platform.

Serialization vocabulary uses the Nanopublication schema for graph links, PROV for derivation, Dublin Core for attribution and a local urn:paper-claims:v1: vocabulary for claim arguments and qualifiers. Stable local URNs support reruns within a source version. No network publication or signature is implied.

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
    "claims": [],
    "graph_file": [],
    "pending": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真的把论文段落拆成一条条可独立判断真假的科研断言，并为每条断言绑定证据片段与来源、输出可机器读取的结构，而不是把整段摘要塞进一个“断言”字段？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：断言是否忠实于原文、证据片段是否真的支持该断言、主体与关系方向是否准确、来源元数据是否真实？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖题目要求的结构层次与字段：断言、主体与关系、证据片段、证据位置、来源元数据、置信度依据、标识符是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：他人能否按记录回到原文，逐条确认断言、证据片段和来源？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同论文材料、相同工具权限下，加载 Skill、插件或工作流后相比基础 Agent 是否改善断言质量与证据质量？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少人工拆分、回原文定位、字段补录的工作量，以及重试和综合资源成本？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明质量或效率改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有方案不具备、或难以稳定实现的拆解、对齐与校验能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：断言粒度判据、证据最小充分性判据、关系类型受控词表映射、去重与合并规则等方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案的边界和价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 是否能正确触发和调用，用户是否能按说明完成一次完整的抽取与导出？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同期刊、不同篇幅和含图表论文、以及重复运行下能否持续产出可用结果？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对扫描版无文本层、原文无法访问、证据跨图表、断言找不到支撑片段、断言与证据冲突、字段缺失等情况的识别与处置能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：SKILL.md、字段字典、抽取规则、配置、示例、适用范围、限制和维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：字段定义、受控词表、抽取脚本、证据定位方法、20 条断言样例和题集能否被他人直接复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的案例、Benchmark、拆解经验、字段规范与真实应用价值？记录 是/否/材料不足，并附文件或位置。
- [ ] GitHub 加分：是否有可匿名验证、直达本作品的真实地址？缺少则留空。

## 限制与失败处理

只接受本导出器产生的 IRI 和普通字符串 N-Quads 子集。非通用 RDF 解析器、无远程发布。 语法不在支持子集或四图交叉污染→拒绝该记录；引文/版本不确定→保留原条目，加入 pending。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

head→三个具名图；provenance→source+location→原文；需单独复核断言是否受证据支持。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

export.export(records) 产生 N-Quads；validate.validate(text,records['sources']) 回读四图、三条图链接、断言元数据和证据来源。例：python -c "import json;from export import export;from validate import validate;d=json.load(open('example.json',encoding='utf-8-sig'));print(validate(export(d),d['sources']))"（在技能目录运行）。

本地对照基线：只验每行终止符。两种人为损坏的输出，比较能否识别图断链与错误引文。 使用同一自建输入、预先指定的期望值；在作品根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 断言完整性

每个断言图需要一个声明节点，其主语、宾语、陈述和适用范围须为非空文字，关系须为 IRI。引文是否支持该科学结论仍需审读。
