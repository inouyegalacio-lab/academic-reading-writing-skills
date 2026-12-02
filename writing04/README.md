# 写作04 · 引用管理

无 formatted 的条目可指定 plan.style=APA7 或 GB/T7714-2015；styles.format_article(record,style) 输入 authors[{family,given}]、year/title/journal/volume/issue/pages 及可选 doi。compile_doc 从唯一引文占位符按首次出现顺序生成编号。APA7 支持常规括号著者年份及同名消歧提示；同年后缀须经核实后填写 year_suffix。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python citations.py draft.txt plan.json synced.json`。

**示例输出（真实本地夹具，非正式案例）**

- APA7 article rendered exactly：基线 0，本方法 1，期望 1。
- GB/T7714-2015 article rendered exactly：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

常规期刊条目、纯文本书目；APA 斜体、复杂姓名、书籍和特例应由目标 CSL/人工处理。

元数据不齐→列缺失字段；同名不同 DOI→保留候选；图注或交叉引用遗漏→以 occurrence ID 对账。

## 交付检查

正文标记→出现位置→稳定文献 ID→作者/年份/题名；检查一次调序和一次删除。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 连字符作者名

APA 期刊条目保留给定名中的连字符，例如 Min-Jae Hye Lee 写作 Lee, M.-J. H.。姓名字段须由调用者区分姓与名。
