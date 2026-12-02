---
name: research-pdf-evidence
description: Parse scientific PDFs into ordered sections, verbatim text, tables and source-linked answers. Use on document parsing, evidence extraction or checking reading order.
---
Read /input/case.json and task.md. Copy case_id and list every original output_contract field and requested artifact. Resolve the PDF and ancillary files from actual mounted paths. Use /app/work for scratch and /app/output for deliverables. Save a partial result.json with the original contract early. Update it after each verified page group.

Run python /skills/weekly-skill/extract.py INPUT.pdf /app/work/lines.json. Use PyMuPDF when available; otherwise use Poppler pdftotext. With neither installed the command writes partial status. No network is needed with either installed. Locate other pinned tools from environment/resources.yaml. The helper returns physical page numbers (1-based), sizes and line boxes in top-left points. Example invocation: python extract.py example.pdf lines.json. Illustrative output fragment: {"id":"p1-l2","bbox":[50,90,160,103],"text":"Sample temperature"}.

Render relevant pages with pdftoppm -f N -l N -r 150 -png INPUT.pdf /app/work/page. Compare line IDs to the original visually. Projection and repeated line starts estimate up to three columns. For unequal or three-column pages, identify gutters from whitespace and repeated line starts, divide vertically at full-width headings, captions and floats, then read each band column by column. Inspect the last and first lines at column/page transitions. Remove repeated running heads and footers from body but keep their source records. Preserve footnotes, references, section numbering, and captions as separate elements.

For scanned or garbled regions, render at 300 DPI and use installed Tesseract language packs (tesseract --list-langs). Keep word boxes from TSV, map pixels to points using actual rendered page dimensions, and compare uncertain glyphs visually. If rotation or cropping changes coordinates, record the transform or cite pixel boxes with image dimensions. Keep unresolved symbols flagged. For tables inspect grid lines and alignment, preserve units, empty cells, hierarchical headers and merged spans with explicit row/column indices. Link continued tables by caption and matching headers. Read equations from the rendered crop, checking signs, indices, Greek letters and equation numbers. Keep transcription separate from normalized notation.

Write each requested field with its value, source file, physical page, bounding box or line IDs and a short verbatim anchor. Compare every number, unit and table header with the corresponding region. Note conflicting sources separately. For unreported items record searched sections; for unreadable regions record location and failure reason. Check that IDs resolve, cited boxes fall on the page, all requested fields and case_id survive JSON reload, and artifact paths exist. Record status, limitations, uncertainty and changes made to extraction order or OCR. Report partial results for missing inputs or tool failures with the next inspectable location.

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
    "pages": [],
    "headers": [],
    "footers": [],
    "tables": [],
    "formulas": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真的把一份 PDF 解析成可用的结构化结果（正文、章节、表格、公式、图表位置），而不是给一段"看起来像全文"的文本？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：文字内容与原文是否逐字一致、阅读顺序是否正确、表格行列与单元格归属是否准确、公式符号是否失真？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：是否覆盖论文的关键结构：标题、作者与单位、摘要、章节层级、图表与题注、公式编号、参考文献、页眉页脚与脚注？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：每个解析结果能否指回原文的页码、区块位置与解析依据？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同条件下加载 Skill、插件或工作流后，相比不加载的基础 Agent 是否提升解析准确性、版式还原度与可用性？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少解析时间、人工校对、重跑与格式转换的成本？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明解析质量或效率改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有解析方案不具备、或难以稳定实现的能力（如跨栏顺序还原、跨页表格合并、公式结构还原、扫描件增强）？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：版面分析、阅读顺序判定、表格结构重建、公式识别、后处理校验等方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有解析方案的边界与价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 能否正确触发和调用，用户能否按说明完成一次完整解析？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同版式、不同页数、不同语言文档和重复运行下能否持续产出可用结果？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对加密 PDF、无文字层扫描件、图片型表格、乱码字体、页码错乱等情况的识别与处置？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、依赖、配置、示例、适用范围、限制与维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：解析器本体、脚本、配置、样例文档与题集能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的案例、版式样本、Benchmark 与实践经验？记录 是/否/材料不足，并附文件或位置。
- [ ] GitHub 加分：是否有可匿名验证、直达本作品的真实地址？缺少则留空。

## 限制与失败处理

合成样页实测 2–3 横排栏；真实合成 PDF 另测双栏与有线表头。可保留 Unicode，不承诺竖排、任意语种 OCR 或无限页数。页数无硬编码上限；大件需分批并保留物理页偏移。 无解析器→partial 并记录缺失命令；矢量线仅 PyMuPDF 分支可用。无 Tesseract→保留原文或裁剪、记录失败位置；旋转/复杂合并表需人工确认。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

物理页+bbox+anchor；将同页坐标叠加原图，重点核查跨栏线、空格和空单元格。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

extract.extract(pdf,assets) → {pages,status,provenance,uncertainty}；layout.assemble(pages) 接收 width、height、rows 和可选 segments/math_boxes。rows 是 (bbox,text)，segments 是 (x1,y1,x2,y2)。先查 headers/footers 和 continues_from，再按 page/lines 输出；tables.cells 含 row/column/rowspan/colspan，formulas 含 raw、number、crop 和 ocr。

本地对照基线：按纵坐标交错读行。逐行命中金标位置数。夹具给同一组包围框；没有测裸 pdftotext 的真实准确率。 使用同一自建输入、预先指定的期望值；在完整开发工程的根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。

OCR 默认 eng；有匹配的已装语言数据时用 SKILL_OCR_LANG（如 chi_sim+eng）。检测到 OCR、公式裁剪失败或有线/无框表格歧义时，以原图为准；没有绘图原语的 Poppler 分支只产生对齐候选。跨页缩进续接仅标 candidate，不擅自拼接。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 同页混排表格

按边框坐标提取有线表，再在剩余文本中识别无框表候选。只有横线或占位符的行不能单独作为数值列证据。无框表仍需对照原页确认。
