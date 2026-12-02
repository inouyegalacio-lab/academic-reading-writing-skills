# 阅读15 · 双文献知识图谱

rules.align(a,b) 用类型、标识符或相同定义作跨篇对齐；rules.extract_edges(source,para,text,entities) 只从显式英文 uses/measures 及过去式产生有向候选。提交前检查否定、从句和引用归属，人工接受的候选再交 query.run 做端点、来源和查询校验。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python query.py corpus.json graph.json queries.json answers.json`。

**示例输出（真实本地夹具，非正式案例）**

- different physical instances correctly separated：基线 0，本方法 1，期望 1。
- unsupported co-occurrence edges：基线 1，本方法 0，期望 0。

## 适用范围与已知限制

每篇使用自己的 JATS 段号；实例跨篇区分。抽取器仅覆盖明确命名的英语论元和有限动词。

无标识/同义证据不足→unresolved；只有共现→零条边；无查询结果保留检索条件。

## 交付检查

每个节点/边按独立 source_id+paragraph_id 回查 quote；至少三条查询保留返回子图。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 候选边的论文归属

候选关系仅使用归属当前论文的实体；未标来源的实体按调用者提供的当前篇清单处理。跨篇复用同名实体前需补来源。
