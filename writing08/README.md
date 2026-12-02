# 写作08 · 引言与相关工作

audit.audit(draft,data) 同时检查 quote、locator、引文和成稿覆盖。coverage_map.uncovered(draft,data) 返回未覆盖原文区间；纯标题/过渡/参考文献可在 exclusions 中给 kind、唯一 span 和 reason，禁止借排除隐藏实质论断。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python audit.py draft.md ledger.json`。

**示例输出（真实本地夹具，非正式案例）**

- omitted sentence detected：基线 0，本方法 1，期望 1。
- omitted clause detected：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

纯文本或 Markdown，支持中英文 Unicode 区间；唯一逐字 span，重复句需加上下文。

未映射句或新加分句→列字符区间；图表证据缺失→降低贡献范围或保留问题。

## 交付检查

双向检查：引文回到来源，全文反向扫描回台账。即使覆盖完整仍要核对推论强度。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 缺失主张定位

未映射文本返回字符起止位置，使用 draft[start:end] 可还原同一片段。起点包含，终点不含。
