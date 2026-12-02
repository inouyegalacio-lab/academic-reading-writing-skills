# 阅读14 · 纳米出版物

export.export(records) 产生 N-Quads；validate.validate(text,records['sources']) 回读四图、三条图链接、断言元数据和证据来源。例：python -c "import json;from export import export;from validate import validate;d=json.load(open('example.json',encoding='utf-8-sig'));print(validate(export(d),d['sources']))"（在技能目录运行）。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。无需 RDFLib 或 pyparsing；.qa 仅供历史本地 QA，分发时排除。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python export.py records.json claims.nq`。

**示例输出（真实本地夹具，非正式案例）**

- dangling graph detection versus line terminator check：基线 0，本方法 1，期望 1。
- false quote detection versus line terminator check：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

只接受本导出器产生的 IRI 和普通字符串 N-Quads 子集。非通用 RDF 解析器、无远程发布。

语法不在支持子集或四图交叉污染→拒绝该记录；引文/版本不确定→保留原条目，加入 pending。

## 交付检查

head→三个具名图；provenance→source+location→原文；需单独复核断言是否受证据支持。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 断言完整性

每个断言图需要一个声明节点，其主语、宾语、陈述和适用范围须为非空文字，关系须为 IRI。引文是否支持该科学结论仍需审读。
