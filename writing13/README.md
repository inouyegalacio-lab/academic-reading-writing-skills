# 写作13 · LaTeX 构建

static_check.inspect_tex(main) 递归检查字面 input/include、重复 label 与未定义 ref。texbuild.build 记录实际 command、console、status、compiled；无指定引擎或驱动时 status=not_compiled，退出 0，未生成 PDF；语法失败和未解析引用仍是失败。

## 依赖与离线安装

自测解释器 CPython 3.13.9。核心仅用标准库；离线复制 app/submission 即可，不需要 pip install。可选 Tectonic（既有实编记录 0.17.0+20260731），或目标模板指定的 TeX Live/latexmk 和引擎。离线拷贝目标发行版与匹配字体、宏包和资源缓存，将 bin 加入 PATH；缺依赖输出未编译报告。

## 最小调用

在作品根目录运行 `python -B -S src/reproduce.py` 可直接生成自建样例并执行对照，无需另备数据。处理实际文件时，进入 app/submission，按技能文档准备输入后运行 `python texbuild.py example.tex build-example --engine tectonic`。

**示例输出（真实本地夹具，非正式案例）**

- undefined label before compilation：基线 0，本方法 1，期望 1。
- duplicate label before compilation：基线 0，本方法 1，期望 1。

## 适用范围与已知限制

实编需指定工具链；纯标准库模式只验证静态文本，不展开宏、验证字体或估计实际页数。

缺引擎→静态报告保留失败命令及缺失项；离线用 SKILL_TEX_OFFLINE=1 限制 Tectonic 使用缓存；缺资源或编译错误保留控制台。

## 交付检查

打开 build.json；区分 compiled 与 not_compiled。实编时检查最终 PDF 中标签、表格和裁切。 最终产物与来源映射分开保存。结构模板及逐项验收见 app/submission/SKILL.md，测量范围及失败处理见 characterization.json；src/reproduce.py 可在解包副本上运行。

本地重放包：在作品根目录运行 `python -B -S src/reproduce.py --replay-zip NEW.zip`（目标必须不存在）。解压至新目录后再次运行 `python -B -S src/reproduce.py`。包内 app/submission/local-qa 是自建夹具记录，不能作为案例回答。只打包明确文件与技能文本，不访问投递工具。


## 安装目录自检

平台安装后运行 `python -B -S /skills/weekly-skill/selfcheck.py`。此命令只验证已安装模块，使用临时目录和合成输入，不依赖仓库布局。正式案例请继续按题面处理真实材料并写入 /app/output。完整开发包中的 src/reproduce.py 用于本地回归，不是评测时的前置步骤。

## 注释中的引用

静态核验区分转义百分号和行末注释，避免把注释中的引用报成缺失。动态宏和逐字环境仍需结合真实编译日志复核。
