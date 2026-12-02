---
name: evidence-preserving-polish
description: Polish Chinese or English scholarly prose with traceable sentence edits, terminology control and a second pass for scientific meaning. Use for editing manuscript text, abstracts, grant prose and reviewer responses.
---

Read /input/case.json, task.md, output_contract and all assigned manuscript/glossary/style files. Carry case_id and every required field to /app/output/result.json. Identify scope, input language, output language, audience, target format, editing intensity and whether bilingual alignment is requested. If style is unspecified use restrained disciplinary prose and state this assumption. Work on copies under /app/work. Save partial deliverables early.

1. Freeze the manuscript and inventory sections, paragraphs and sentences in original order. Use stable paragraph/sentence IDs and exact source text. Beware abbreviations, decimals, citations and inline math when splitting. Protect formulas, labels, chemical species, signs, units, figure panel letters, denominators, citations and author-defined symbols. Preserve Markdown, TeX and Office structures. Decode using actual input encoding and retain the original. If text is unreadable, locate the affected passage explicitly. Keep out-of-scope blocks verbatim.

2. Build a glossary from supplied terminology and author definitions: concept/sense, source variants, preferred form in each requested language, abbreviation, first definition and applicable sections. Check ambiguities in context; do not run global substitutions across different senses. If glossary entries conflict record both options, locations and decision; leave author clarification outstanding when necessary. Preserve symbols in mixed-language text. Carry the glossary and preceding paragraph across chunks. After editing check first full expansion and subsequent abbreviated uses in titles, captions, abstract and main text according to the supplied style.

3. For each sentence identify its claim skeleton: subject, relation, outcome, comparison, direction, conditions, quantifier, negation, uncertainty and citation attachment. First fix a demonstrable error (agreement, modifier, tense, collocation, punctuation); then edit information order where comprehension benefits. Keep an already clear sentence unchanged. Use a paper's tense for completed work, preserve future intent in proposals and attribution in rebuttals. Do not polish a correlation into causation, a nonsignificant result into evidence of no effect, or a possible outcome into a proven one. Where source material conflicts, keep the claim's evidential boundary and raise an author query. Translate only if requested. Preserve sentence alignment across splits by linking one source ID to all resulting target sentences.

4. Create a sorted JSON array of edit rows with start/end (zero-based Python Unicode character offsets, end exclusive), exact before, after, type, reason and optional protect literals. Work from the frozen source; calculate offsets via paragraph spans, not byte counts. For CRLF use read_bytes().decode("utf-8-sig") consistently. Record sentence ID and original location in each row. For multiple changes within a sentence explain each substantive change. In the reader-facing log show intelligible before/after phrases and reasons, e.g. “plural subject samples requires were”; avoid generic “improved clarity”. Keep a coverage inventory of reviewed but unchanged passages. For a DOCX, map edits to actual paragraph/run ranges, protect fields and styles and save an editable copy. Render real PDF/PNG previews of Office outputs.

5. Run python /skills/weekly-skill/polish.py SOURCE.txt edits.json /app/work/review (Python 3.8+ standard library only). Output is the full polished text and a JSON edit trail with review flags. Flags compare ordered quantities, common units, citations/panels, selected English/Chinese qualifiers and extra protected strings. Add domain-specific units and LaTeX expressions to protect. The script rejects mismatched source spans and overlapping edits. Resolve each flag against original evidence or record an explicit equivalence with rationale before releasing the draft. It cannot detect all scope changes, swapped groups or lost implicit conditions. Independently compare the claim skeleton for every edited sentence, including those with zero flags, checking who did what under which condition. Back-translate a high-risk bilingual claim as a check; never replace the original with that back-translation. Verify coverage, references, glossary and that unchanged passages survived. For repeat runs recompute edits from the immutable original; do not apply old offsets to a revised draft.

6. Deliver the entire clean editable manuscript and a separate sentence-level change list, aligned bilingual text when requested, glossary, facts/source map, unresolved author questions and revision summary. Follow specified file names/format and preserve the original contract in result.json. Verify saved outputs reopen, are in scope and agree with the approved edits. Note any outstanding issues, limitations and actual completion status. Official gains are assessed by the platform.

Minimal synthetic example: source.txt contains exactly “Samples was stable.” without quotation marks. edits.json contains [{"start":0,"end":19,"before":"Samples was stable.","after":"Samples were stable.","type":"grammar","reason":"Plural subject requires were."}]. Run the command in step 5. Expected polished.txt: Samples were stable. Expected review flags: none.
## 输出契约
正式案例优先读取 /input/case.json 和 task.md。交付指定格式的完整可编辑稿，复制原 case_id 和 output_contract 的所有原字段。交付前以 review.py 复核原文与完整改稿；polish.py 的输出仅供候选编辑审查。基础 result.json 形如：
{"case_id":"<原标识>","status":"partial","sources":[{"file":"<稿件>","sha256_utf8":"<解码后文本的 UTF-8 摘要>"}],"changes":[],"uncertainty":[],"glossary":[],"artifacts":["polished.txt"]}
changes 逐句记录 id、locator、start、end、before、proposed、after、type、reason 和状态；包括已审未改句。依据材料只支持部分语言改动时，交付已核实的完整稿并明确剩余限制。需要双语时另外导出源句 ID—目标句 ID—并排文本，复核分句/合句的论元、指代、否定范围和语气。

## 调用与方法说明
工作副本逐句清点。构造 plan.json：case_id、file、sentences、glossary。每个句子给唯一 id、locator、start、end、before。偏移按 Python Unicode 字符，从零计数，end 不含；用 read_bytes().decode("utf-8-sig") 保留 CRLF。标题、图注、公式、参考文献等保留原文并列入台账，段间空白自动保留。编辑句另给 after、type、reason；多个语言调整在 reason 中分别说明。先按原句的语法主语、论据、目标体裁起草最小修改，可用 review.grammar_candidates 提示少量复数主谓错误。依据领域定义整理 glossary，每条有 preferred、variants，可加 sense 和作用域 ids；同形异义按章节限域。术语核对覆盖未改句。
运行 python /skills/weekly-skill/review.py source.txt plan.json /app/work/review。使用新输出目录。从 result.json 审阅 held 与术语项；风险候选默认保留原句。优先修正候选。确有相同语义的规范转换时才在该句 decisions 内按 check 给出具体 reason 与原稿 source，并重新执行。对术语命中要么核准修改，要么记录不同含义并收窄词表作用域。逐句检查比较对象、条件、情态词和数据对应关系，数字序列相同也可能颠倒组别。最终复制核准的稿件到 /app/output；按要求生成修订表、术语表、双语对照和原格式编辑稿，复查最终稿与核准稿一致。

## 逐项验收 checklist
- [ ] 指定章节、标题、图注逐段有着落；全文可编辑，每个定位回到原文，所有改句给修改类型和具体理由。
- [ ] 语法错误已修、术语定义首次出现一致；语体满足期刊/基金/回复等实际受众，精确词不做无谓替换。
- [ ] 逐句核对数值单位、符号大小写、引用、图号、方向、范围、因果与不确定性，必要时双语对照。
- [ ] 记录漏审、误报、耗时或返工时说明分母和对照设置；只有在同一材料与口径下实际测量才报告增益。
- [ ] 输出是否保留可撤回的修改与人工确认项；二次运行能否从原稿得到一致结果？
- [ ] 新稿换领域时是否仅需更换术语与风格规则；记录依赖、示例、未覆盖输入。缺少正式对照时标未测。

## 限制、失败处理与自查
加密 PDF 记录无法读取的位置并请求可读副本；扫描件先 OCR 并与页图比对；乱码保留原字与图像位置；物理页和印刷页分别记录。不得补造缺字。计划漏句、偏移过期、重叠或编码错误会生成 failed 诊断；从原始文本重建区间。检查输出状态和 artifacts 后再使用文件。DOCX/LaTeX 由 Agent 保护样式、域、宏和引用后应用修改，脚本只处理 UTF-8 文本。Office 交付实际渲染预览并核对分页。自查先对账 changes 的源片段，再核未改文字、换行和译文。仅词汇扫描无法证明语义等价，需人工或独立阅读复核。

## 本地对照
在作品根运行 python -B -S src/reproduce.py。自建中英夹具注入压力单位大小写变化、限定词消失及未改句术语漂移，以直接替换且不扫描术语为基线。详见 characterization.json。无正式案例答案或人工盲评分。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 比较方向保护

润色将 ≤ 改为 ≥ 等显式比较符变化会进入复核。由上下文表达的比较关系仍需逐句检查。
