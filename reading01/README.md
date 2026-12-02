# 阅读01 · 科研 PDF 结构解析

extract.extract(pdf,assets) → {pages,status,provenance,uncertainty}；layout.assemble(pages) 接收 width、height、rows 和可选 segments/math_boxes。rows 是 (bbox,text)，segments 是 (x1,y1,x2,y2)。先查 headers/footers 和 continues_from，再按 page/lines 输出；tables.cells 含 row/column/rowspan/colspan，formulas 含 raw、number、crop 和 ocr。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。实测可选 PyMuPDF 1.28.2；离线安装示例：python -m pip install --no-index --find-links WHEELS PyMuPDF==1.28.2。Poppler 与 Tesseract 可用系统离线包；版本来自运行时 provenance。本机未验证 Tesseract 识别质量。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python extract.py input.pdf output.json`。

**示例输出（真实本地夹具，非正式案例）**

- 2-column correct positions：基线 2，本方法 6，期望 6。
- 3-column correct positions：基线 3，本方法 9，期望 9。

## 适用范围与已知限制

合成样页实测 2–3 横排栏；真实合成 PDF 另测双栏与有线表头。可保留 Unicode，不承诺竖排、任意语种 OCR 或无限页数。页数无硬编码上限；大件需分批并保留物理页偏移。

无解析器→partial 并记录缺失命令；矢量线仅 PyMuPDF 分支可用。无 Tesseract→保留原文或裁剪、记录失败位置；旋转/复杂合并表需人工确认。

## 交付检查

物理页+bbox+anchor；将同页坐标叠加原图，重点核查跨栏线、空格和空单元格。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

## 同页混排表格

按边框坐标提取有线表，再在剩余文本中识别无框表候选。只有横线或占位符的行不能单独作为数值列证据。无框表仍需对照原页确认。
