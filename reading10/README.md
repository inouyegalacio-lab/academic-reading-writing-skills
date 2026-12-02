# 阅读10 · 可重定位笔记

relocate.ordered_blocks([{width,rows}]) 处理每页坐标行；relocate.relocate(old,quote,new_blocks) 仅当同一文档新版本有唯一命中时给出新地址；保留原 anchor 和 candidates；对更新后的块重跑 anchors.verify。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python anchors.py source.txt`。

**示例输出（真实本地夹具，非正式案例）**

- correct positions in row-first or column-first order：基线 2，本方法 4，期望 4。
- source quote recovered after cover inserted：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

纯文本 form-feed 分页，或传入横排 2–3 栏坐标行；自测为双栏和新增封面，要求同一来源版本链。

引文多处出现→ambiguous；正文变化→missing；无原版则只报告新位置候选。

## 交付检查

笔记 ID→source_id→新旧块地址→逐字引文；统计无证据与歧义项。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 笔记标识核验

核验器逐条报告缺失、空白和非文本标识，同时继续检查同批其他笔记。
