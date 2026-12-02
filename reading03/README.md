# 阅读03 · 锚定句级翻译

sentences.align([{page,paragraph,source,target}]) 先按段落切句，输出句 ID、原文字符区间和逐句译文候选；数量不等时保留整段并置 review。sentences.glossary(rows,preferred) 按作者给定词表、全词命中、首次出现和后续 ID 生成术语记录，再用 audit.audit 对作用域内译名复查。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python audit.py ledger.json`。

**示例输出（真实本地夹具，非正式案例）**

- paragraph locator versus sentence IDs：基线 1，本方法 2，期望 2。
- source sentences retained on count mismatch：基线 1，本方法 2，期望 2。

## 适用范围与已知限制

已测英文原句、简体中文译文、两句一个段落；按段输入，无 PDF 页数假设。缩略语规则有限，等句数也可能错位。

一句拆为多句→保留原段、人工填写映射；术语多义→分 sense 和适用 ID，不自动采纳译法。

## 交付检查

用页、段、区间切回原句并逐条核对限定词；同义改写需解释。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

## 英文引号与双语定位

句号紧跟英文或弯引号且下一句以大写字母开头时，结束引号归入前句。缩写和复杂嵌套引号仍需逐句核对。
