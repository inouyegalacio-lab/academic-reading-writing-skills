---
name: verified-latex-manuscript
description: Write, adapt and repair editable LaTeX projects; rebuild with the specified engine, diagnose the final log and verify the rendered equations, tables, citations and template.
---

Read /input/case.json, task.md and actual mounted files. Capture case_id, original output_contract, source/target languages, requested changes, template, engine, bibliography backend and reference output. Identify the root containing documentclass; follow input/include, bibliography and graphicspath relative to the actual working directory. Inventory supplied cls/sty/bst/bib/images/fonts and missing items. Identify protected publisher template components and required metadata from its documentation. Copy the source tree to /app/work; keep input unchanged. Save an early partial /app/output/result.json with outstanding work.

Map each requested change to a source path, source passage or supplied figure/table and an acceptance check. Capture numeric cells with headers/units, equation symbols and labels before changing layout. Preserve citations, Unicode text, multilingual fonts, authorship and source precision. Use the supplied content to write full editable environments, including align/aligned for multistep equations; align at meaningful operators and suppress numbers only on intended lines. Keep stable label keys, place float labels after captions and place equation labels inside numbered environments. For large tables split longtable headers appropriately or use paragraph-width columns. Verify landscape/double-column exceptions against the template. Do not replace missing materials with guessed plots or compile by silently discarding equations, citations, template classes or content.

Build from the actual project root using its declared toolchain. Generic helper: python /skills/weekly-skill/texbuild.py path/main.tex /app/work/build-01 --engine xelatex. Requires Python 3.8+ and latexmk plus named engine for xelatex/pdflatex/lualatex; bibliography jobs need biber or bibtex as specified. Tectonic is supported for compatible projects. An empty/new output directory prevents stale PDFs or aux files masquerading as success. Runs retain console.txt, final .log, build.json and PDF when produced. The helper disables local latexmk rc files; if the supplied template requires custom steps, inspect the documented recipe and run the required stages explicitly in the case environment, recording commands and logs. For manual builds run engine, bibliography processor on the job basename when required, then engine until references stabilize. Respect the task-specified engine. Record distribution version, exact engine version, class/package versions (log or listfiles), fonts, source tree/asset hashes, working directory, bibliography backend and commands/pass counts. Identify which values could not be determined.

On failure use file:line diagnostics or the log input-file stack and l.N lines to locate the first causal issue. Check the preceding source as well. Fix unmatched delimiters before later cascading messages. Check missing class/package paths, incompatible options, missing font/glyphs and graphics path case. Inspect .blg/.bcf for backend mismatch and missing keys; resolve undefined labels by comparing exact ref/label keys across included files. For overfull boxes inspect the rendered location and measure affected columns; avoid global font shrinkage. Record each change with file/line, before/after, diagnostic and reason. Rebuild to a new output directory and compare the final log with previous findings. For unavailable dependencies leave the project usable, log the exact failed command and publish partial status.

Inspect the actual PDF: render affected pages at readable resolution using available PDF tools, compare with reference panels and tables at the same scale, check symbols, signs, indices, units, numbered references, caption placement, clipping, font substitution and mandatory fields. Validate the bibliography and citations against actual source keys. For a supplied reference PDF align pages by content when pagination changes. Record actual comparison findings per location. If no reference PDF is supplied compare against source values and stated template constraints. A clean compiler log does not establish semantic or visual fidelity.

Deliver the complete editable project, referenced assets, requested PDF/preview, changes and rebuild instructions under /app/output. Rebuild from the delivered tree independently and confirm all relative paths resolve. Preserve every original contract field, case_id, sources, status and uncertainty in result.json. Separate unresolved warnings from completed checks and mark a missing required PDF as partial.

Minimal illustrative call: python texbuild.py example.tex build-example --engine tectonic. The bundled synthetic source contains an equation and a table whose first references precede their definitions. Expected final PDF: both references resolve to 1, rows A and B report 2 and 4 mV and the mean is 3 mV. Tectonic needs cached or available TeX resources; logs and the PDF are written under build-example.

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
    "source_project": [],
    "build_report": [],
    "diagnostics": [],
    "previews": []
  }
}
```

## 逐项验收 checklist

- [ ] 实际效果 / 任务完成度 15 分：是否真正交付了能在指定模板下编译通过、并可并入稿件的 .tex 成果？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果正确性 15 分：编译产物中的公式、表格、引用与版式是否与原文意图及模板要求一致？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果完整性 5 分：任务要求的改动点、模板必填项与配套文件是否逐项覆盖？记录 是/否/材料不足，并附文件或位置。
- [ ] 实际效果 / 结果可核验性 5 分：源码改动、编译过程和产物是否能被独立复核？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 质量增益 15 分：相同工程与环境下加载 Skill 后，相比不加载的基础 Agent 是否提升编译成功率与修复正确率？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 效率增益 5 分：是否减少定位报错、查宏包文档、反复编译和人工核对的成本？记录 是/否/材料不足，并附文件或位置。
- [ ] 使用增益 / 增益可验证性 5 分：是否通过公平对照证明质量或效率改善？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 新增能力 5 分：是否形成基础 Agent 或现有方案不具备、或难以稳定实现的能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 方法改进 5 分：错误分类、修复策略、编译验证闭环等方法是否带来实质改进？记录 是/否/材料不足，并附文件或位置。
- [ ] 创新增益 / 创新证据 5 分：是否证明创新点相对已有方案的边界和价值？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 调用与易用性 3 分：Agent 是否能正确触发并识别工程结构，用户是否能按说明完成一次编译-修复流程？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 运行稳定性 4 分：在不同模板、不同 TeX 发行版和重复运行下能否持续产出可编译且一致的源码？记录 是/否/材料不足，并附文件或位置。
- [ ] 可靠体验 / 异常处理 3 分：对缺宏包、缺字体、报错级联、模板类文件缺失、权限不足等情况的识别与处置能力？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 文档完整性 3 分：使用说明、环境依赖、配置、示例、适用范围、限制和维护信息是否齐全？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 资源可复用性 4 分：Skill 本体、脚本、示例工程、检查清单和评分表能否被他人复用？记录 是/否/材料不足，并附文件或位置。
- [ ] 生态贡献 / 分享推广价值 3 分：是否沉淀可分享的案例、查错方法、Benchmark 和真实应用价值？记录 是/否/材料不足，并附文件或位置。

## 限制与失败处理

实编需指定工具链；纯标准库模式只验证静态文本，不展开宏、验证字体或估计实际页数。 缺引擎→静态报告保留失败命令及缺失项；离线用 SKILL_TEX_OFFLINE=1 限制 Tectonic 使用缓存；缺资源或编译错误保留控制台。

材料是加密 PDF 时保留文件标识并请求可读取版本；扫描件无文字层时仅对实际页做 OCR、比对裁剪；字体乱码保留原字符与位置并核对渲染；页码错乱分别记录物理页、印刷页、来源版本，以唯一短引重定位。无法定位时标 partial，禁止造页码。非 PDF 输入以原生段号、路径或配置键为准。

## 自查方法

打开 build.json；区分 compiled 与 not_compiled。实编时检查最终 PDF 中标签、表格和裁切。 重读最终结果及引用文件。运行 python /skills/weekly-skill/contract_check.py /input/case.json /app/output/result.json；输出 [] 表示已检查的基本字段和产物路径通过。案例额外枚举、材料真实性与语义支持仍逐项人工或 Agent 核查。

## 方法说明与对照

static_check.inspect_tex(main) 递归检查字面 input/include、重复 label 与未定义 ref。texbuild.build 记录实际 command、console、status、compiled；无指定引擎或驱动时 status=not_compiled，退出 0，未生成 PDF；语法失败和未解析引用仍是失败。

本地对照基线：无编译日志时只扫日志。自建源码各含一个缺标签和一个重复标签，对比不依赖引擎时的检出数。 使用同一自建输入、预先指定的期望值；在完整开发工程的根目录运行 python -B -S src/reproduce.py，查看 COMPARE 行。结果与适用边界见 characterization.json。这是机制对照，不能推算基础 Agent、三个正式案例的表现或正式评分。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

交付前运行 `python contract_check.py case.json result.json`（脚本位于技能目录）。输出空数组表示所检查字段和产物路径通过。错误路径中的数组下标从 0 开始。支持类型、枚举、必填键、字符串最短长度和数组元素检查。其他正式案例约束仍按题面逐项确认。

## 注释中的引用

静态核验区分转义百分号和行末注释，避免把注释中的引用报成缺失。动态宏和逐字环境仍需结合真实编译日志复核。
