# 写作09 · 方法与实验

reconcile.reconcile(root,rows) 按 run/phase/object/name 选取同作用域的生效/配置/默认值。统一整数与等值浮点比较；布尔和字符串不作数值。坏指针或文件缺失只将受影响参数置 partial，保留其他行；看 unresolved 中的具体文件、指针和异常。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。本题可调用函数直接处理已经解码的文本/JSON，无需第三方包。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python reconcile.py SOURCE_ROOT plan.json facts.json`。

**示例输出（真实本地夹具，非正式案例）**

- numeric representations classified as distinct：基线 2，本方法 1，期望 1。
- remaining verified phase after bad pointer：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

标量 JSON 参数，单位在比较前人工对齐。不能推断未记录的有效值、版本或实验状态。

有效记录矛盾→conflict 且值为空；文件不存在→partial；键重复→先按阶段/对象区分再核对。

## 交付检查

从正文参数返回材料 file/pointer、run 和 phase；逐项检查 units、冲突和未解决项。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。

## 标量文件的来源指针

空指针读取整个 JSON 标量；斜杠指针读取对象中名称为空的字段。若路径指向对象或数组，保留无法作为标量证据的错误。
