# LaTeX 检查清单

## 1. 导言区顺序

```
\documentclass → geometry/字体 → 数学 → 表格 → 图 → 引用/超链接 → 自定义
```

常见坑：

| 现象 | 原因 | 处置 |
|---|---|---|
| `\cite` 显示 `[?]` | 只跑了一遍，或没跑 bibtex | 至少 `pdflatex → bibtex → pdflatex ×2` |
| 宏包冲突（`Option clash`） | 同一宏包被重复加载且选项不同 | 合并为一次加载，选项取并集 |
| 中文变成乱码/报错 | pdflatex + 中文字符 | 改 `xelatex` + `\usepackage[UTF8]{ctex}` |
| `_` `&` `%` 报错 | 正文里没转义 | 用 `\_` `\&` `\%`，或走 `\textbackslash{}` |

## 2. 数学

- 行内 `$...$`，独立公式 `\[...\]` 或 `equation`；多行对齐用 `align`；
- 每个编号公式若被正文引用，必须 `\label{eq:x}` + `\eqref{eq:x}`；
- 变量斜体、单位正体：`$v = 3\,\mathrm{m/s}$`；
- 不把 `\text{}` 当中文容器——中文用 ctex 环境的正常文本。

## 3. 表格与浮动体

| 要求 | 做法 |
|---|---|
| 三线表 | `booktabs` 的 `\toprule/\midrule/\bottomrule`，不用竖线 |
| 宽表 | `tabularx` 或 `\resizebox`（后者是掩盖，优先改列宽/换行） |
| 跨页 | `longtable`，并检查表头重复 |
| 位置 | `[htbp]`，不要写死 `[h]` 导致浮动体堆积 |
| 标题 | `\caption` 在表上方、图下方（按目标模板） |

## 4. 引用与交叉引用

- `\label` 放在 `\caption` **之后**，否则编号可能指错；
- `\cite{a,b}` 多引用用逗号，不要重复写 `\cite{a}\cite{b}`；
- 未引用的 bib 条目在用 `\bibliography` 时不会打印（`plain` 样式），要显式 `\nocite{key}`；
- 换模板后重跑 bibtex，别只跑 pdflatex。

## 5. 模板适配（迁移稿件时）

1. 先备份原导言区，再按模板要求替换 `\documentclass` 与必填宏包；
2. 逐项核对模板必填字段（标题、作者单位、摘要字数、关键词、基金号）；
3. 版式合规检查：页边距、字号、行距、图表标题字号；
4. 迁移后必须重新编译三轮，并核对页数、图号、表号、参考文献编号是否连续。

## 6. 可重复构建记录

交付时写清：

```
引擎与版本：tectonic 0.15 / TeX Live 2025 / MiKTeX 24.x
编译命令  ：pdflatex → bibtex → pdflatex ×2（或者 xelatex ×3）
宏包依赖  ：amsmath, booktabs, graphicx, hyperref, ctex(如需中文)
字体依赖  ：（用系统字体时列出字体名与版本）
已知警告  ：overfull hbox 3 处（页 4/7/9），不影响内容
```

没有这段记录，"别人能编出同一份"就无从谈起。

## 7. 自查

1. 从干净目录跑一遍完整命令序列，能否得到 PDF？
2. 有没有 `[?]`、`??` 这类未解析引用？
3. 每个 `\ref` 都能指到存在的 `\label`？
4. 中文稿件是不是用了 xelatex？
5. 交付里是否包含构建记录，而不是只有 PDF？
