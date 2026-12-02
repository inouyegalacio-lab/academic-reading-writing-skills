# 写作02 · 可追溯的学术语言润色
本地用 Python 3 标准库执行，无需安装包或联网。将技能目录复制到工作环境即可。适合已经可以定位句子和修改范围的中英文文本。术语与语域由稿件和任务指定；跨语言论证、Office 修订和版面保真需另作复核。
## 最小调用
在技能目录将 “Samples was stable.” 原样写入 UTF-8 source.txt（无引号），plan.json 写入下列对象：
```json
{"file":"source.txt","case_id":"demo","sentences":[{"id":"P1S1","locator":"P1","start":0,"end":19,"before":"Samples was stable.","after":"Samples were stable.","type":"agreement","reason":"Plural subject takes were."}],"glossary":[]}
```
运行 `python review.py source.txt plan.json out`。示例输出为 `Samples were stable.` 和含逐句对照的 result.json。若句尾附加换行，工具会保留该换行。
## 验证与边界
作品根目录运行 `python -B -S src/reproduce.py`。测试正常修改、保留原句、数据与公式保护、术语和 CRLF 全文回写。风险候选需查看 uncertainty。输入缺页、科学事实冲突或双语证据不足时，在结果中标出需要作者确认的位置。术语识别采用显式变体；语序、因果和否定范围仍需对照原文逐句判断。

## 比较方向保护

润色将 ≤ 改为 ≥ 等显式比较符变化会进入复核。由上下文表达的比较关系仍需逐句检查。
